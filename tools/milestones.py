"""Create or verify the character project's explicitly selected milestone ZIPs."""
import argparse
import hashlib
import json
import re
import stat
import zipfile
from pathlib import Path

TOOLS = Path(__file__).absolute().parent
ROOT = TOOLS.parent
TMP = ROOT / "tmp"
ARCHIVE = ROOT / "archive"
ROUND = re.compile(r"(?:avatar|sculpt|face)_r[0-9]{2,5}")
CHUNK = 2**20


def check(ok, detail):
    if not ok:
        raise ValueError(str(detail))


def safe(path, directory=False):
    info = path.lstat()
    check(not getattr(info, "st_file_attributes", 0) & 1024, path)
    check(stat.S_ISDIR(info.st_mode) if directory else
          stat.S_ISREG(info.st_mode) and info.st_nlink == 1, path)
    return path


def digest(stream, target=None):
    sha = hashlib.sha256()
    for block in iter(lambda: stream.read(CHUNK), b""):
        sha.update(block)
        if target is not None:
            target.write(block)
    return sha.hexdigest()


def sha256(path):
    with safe(path).open("rb") as stream:
        return digest(stream)


def catalog():
    profile = json.loads(safe(TOOLS / "milestones.json").read_bytes())
    check(set(profile) == {"milestones", "dependencies", "current"}, "Unknown retention role")
    seen = set()
    for rows in profile.values():
        for name, reason in rows.items():
            check(ROUND.fullmatch(name) and name not in seen and reason.strip(), name)
            seen.add(name)
    return profile


def sources(stages):
    safe(TMP, True)
    paths = {}
    for names in stages.values():
        for name in names:
            folder = safe(TMP / name, True)
            files = {p.name: safe(p) for p in sorted(folder.iterdir())}
            check(files, name)
            if "manifest.json" in files:
                m = json.loads(files["manifest.json"].read_bytes())
                check(m.get("run") == name and m["outputs"].keys() <= files.keys(), name)
            for path in files.values():
                paths[path.relative_to(ROOT).as_posix()] = path
    return paths


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode()


def write_zip(path, paths, stages):
    hashes = {}
    with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for key, source in paths.items():
            with safe(source).open("rb") as src, z.open(key, "w") as dst:
                hashes[key] = digest(src, dst)
        z.writestr("INDEX.json", encode({"stages": stages, "sha256": hashes}))


def verify_zip(path, paths, stages):
    with zipfile.ZipFile(safe(path)) as z:
        check(sorted(z.namelist()) == sorted([*paths, "INDEX.json"]), path)
        index = json.loads(z.read("INDEX.json"))
        check(index["stages"] == stages and index["sha256"].keys() == paths.keys(), path)
        for key, source in paths.items():
            with z.open(key) as stream:
                check(digest(stream) == index["sha256"][key] == sha256(source), key)
            if source.name == "manifest.json":
                for leaf, expected in json.loads(source.read_bytes())["outputs"].items():
                    check(index["sha256"].get(key.rsplit("/", 1)[0] + "/" + leaf) == expected, key)
    return sha256(path)


def inventory(*, full=False, compare=False):
    """Verify historical ZIPs. Membership is not a reason to retain the live folder."""
    safe(ARCHIVE, True)
    sums = json.loads(safe(TOOLS / "archive_sha256.json").read_bytes())
    for record in TOOLS.glob("milestone_*.sha256"):
        name = record.stem.removeprefix("milestone_")
        check(ROUND.fullmatch(name), record)
        sums[record.stem] = safe(record).read_text(encoding="ascii").strip()
    archived = {}
    for group, sha in sums.items():
        check(re.fullmatch("(?:[0-9]{2}|milestone)_[a-z0-9_]+", group), group)
        path = ARCHIVE / (group + ".zip")
        check(sha256(path) == sha, path)
        with zipfile.ZipFile(path) as z:
            index = json.loads(z.read("INDEX.json"))
            hashes = index["sha256"]
            if group.startswith("milestone_"):
                check(hashes and all(k.startswith("tmp/" + group.removeprefix("milestone_") + "/") for k in hashes), path)
            check(sorted(z.namelist()) == sorted([*hashes, "INDEX.json"]), path)
            for key, expected in hashes.items():
                base, name, leaf = key.split("/")
                check(base == "tmp" and ROUND.fullmatch(name) and leaf not in ("", ".", "..")
                      and not any(x in leaf for x in ("\\", ":")), key)
                entry = archived.setdefault(name, {"group": group, "hashes": {}, "compressed": 0})
                check(group == entry["group"], name)
                entry["hashes"][leaf] = expected
                entry["compressed"] += z.getinfo(key).compress_size
                if full:
                    with z.open(key) as stream:
                        check(digest(stream) == expected, key)
        if full:
            print(path.name, len(hashes), "files", path.stat().st_size, "bytes", flush=True)
    if compare:
        safe(TMP, True)
        focus = catalog()
        for name in focus["milestones"]:
            check(name in archived, "Missing branch " + name)
        for name, entry in archived.items():
            folder = TMP / name
            if not folder.exists():
                continue
            files = sources({"live": [name]})
            check({p.name: sha256(p) for p in files.values()} == entry["hashes"], name)
        for name in (*focus["current"], *focus["dependencies"]):
            folder = safe(TMP / name, True)
            manifest = json.loads(safe(folder / "manifest.json").read_bytes())
            check(name == manifest["run"] and manifest["outputs"], name)
            for leaf, expected in manifest["outputs"].items():
                check(re.fullmatch(r"[a-zA-Z0-9_.-]+", leaf) and sha256(folder / leaf) == expected, name)
    return archived


def report(profile, archived, *, with_tmp=True):
    total = sum(p.stat().st_size for p in ARCHIVE.glob("*.zip"))
    if with_tmp and TMP.exists():
        size = sum(p.stat().st_size for p in safe(TMP, True).rglob("*") if p.is_file())
        print(f"tmp {size / 2**30:.3f} GiB + ZIP {total / 2**30:.3f} GiB = {(size + total) / 2**30:.3f} GiB")
    selected = 0
    for name, reason in profile["milestones"].items():
        row = archived.get(name)
        if row:
            selected += row["compressed"]
        print(name, row["group"] if row else "未収録", reason)
    print("ZIP bytes", total, "selected member bytes", selected)
    for group in sorted({row["group"] for row in archived.values()}):
        names = [n for n, row in archived.items() if row["group"] == group]
        print(group, len(names), "rounds", "milestones", sorted(set(names) & profile["milestones"].keys()))


def create_one(name, profile, archived):
    """Never package an evaluation, a dependency or a previously archived kit twice."""
    check(name in profile["milestones"], "Only an explicit milestone can be archived")
    if name in archived:
        print(name, "already in", archived[name]["group"])
        return
    stages = {profile["milestones"][name]: [name]}
    paths = sources(stages)
    manifest = json.loads(safe(TMP / name / "manifest.json").read_bytes())
    check(set(manifest["outputs"]) | {"manifest.json"} == {p.name for p in paths.values()}, name)
    for leaf, sha in manifest["outputs"].items():
        check(sha256(TMP / name / leaf) == sha, leaf)
    path = ARCHIVE / ("milestone_" + name + ".zip")
    if not path.exists():
        write_zip(path, paths, stages)
    sha = verify_zip(path, paths, stages)
    with (TOOLS / (path.stem + ".sha256")).open("x", encoding="ascii") as out:
        out.write(sha + "\n")
    print(path.name, sha)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["report", "create", "verify", "standalone"])
    parser.add_argument("--round")
    args = parser.parse_args()
    safe(ROOT, True)
    profile = catalog()
    archived = inventory(full=args.command in ("verify", "standalone"), compare=args.command == "verify")
    if args.command == "create":
        if not args.round:
            parser.error("create needs --round and an explicit milestone")
        create_one(args.round, profile, archived)
    else:
        report(profile, archived, with_tmp=args.command != 'standalone')


if __name__ == "__main__":
    main()
