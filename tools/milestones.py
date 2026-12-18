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


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode()


def manifest_hashes(name, raw):
    manifest = json.loads(raw)
    outputs = manifest["outputs"]
    check(manifest["run"] == name and outputs and isinstance(outputs, dict), name)
    seen = {"manifest.json"}
    for leaf, sha in outputs.items():
        check(re.fullmatch(r"[A-Za-z0-9_-]+\.[A-Za-z0-9]+", leaf)
              and leaf.lower() not in seen and re.fullmatch("[a-f0-9]{64}", sha), leaf)
        seen.add(leaf.lower())
    return {**outputs, "manifest.json": hashlib.sha256(raw).hexdigest()}


def sources(name):
    check(ROUND.fullmatch(name), name)
    folder = safe(safe(TMP, True) / name, True)
    paths = {p.name: safe(p) for p in sorted(folder.iterdir())}
    hashes = manifest_hashes(name, paths["manifest.json"].read_bytes())
    check(paths.keys() == hashes.keys(), "Unexpected or missing files in " + name)
    for leaf, path in paths.items():
        check(sha256(path) == hashes[leaf], path)
    return paths, hashes


def write_zip(path, name, paths, hashes):
    """One exact version directory. No shared files at the extraction root."""
    check(ROUND.fullmatch(name) and path.stem == name, name)
    check(paths.keys() == hashes.keys(), name)
    with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for leaf, source in sorted(paths.items()):
            check(source.name == leaf and source.parent.name == name, leaf)
            with safe(source).open("rb") as src, z.open(name + "/" + leaf, "w") as dst:
                check(digest(src, dst) == hashes[leaf], source)


def inspect_zip(name, expected_sha, *, full):
    check(ROUND.fullmatch(name), name)
    path = safe(ARCHIVE, True) / (name + ".zip")
    check(sha256(path) == expected_sha, path)
    with zipfile.ZipFile(safe(path)) as z:
        prefix = name + "/"
        hashes = manifest_hashes(name, z.read(prefix + "manifest.json"))
        check(sorted(z.namelist()) == sorted(prefix + leaf for leaf in hashes), path)
        for entry in z.infolist():
            check(not stat.S_ISLNK(entry.external_attr >> 16), entry.filename)
            if full:
                with z.open(entry) as stream:
                    check(digest(stream) == hashes[entry.filename[len(prefix):]], entry.filename)
    return {"hashes": hashes, "bytes": path.stat().st_size}


def checksums():
    pins = json.loads(safe(TOOLS / "archive_sha256.json").read_bytes())
    for name, sha in pins.items():
        check(ROUND.fullmatch(name) and re.fullmatch("[a-f0-9]{64}", sha), name)
    return pins


def inventory(*, full=False, compare=False, only=None):
    """An individual check never has to open a sibling archive."""
    pins = checksums()
    if only is not None:
        check(only in pins, "Unknown archive " + only)
        pins = {only: pins[only]}
    archived = {}
    for name, expected in pins.items():
        row = inspect_zip(name, expected, full=full)
        if compare and (TMP / name).exists():
            check(sources(name)[1] == row["hashes"], name)
        archived[name] = row
    if compare and only is None:
        profile = catalog()
        for name in profile["milestones"]:
            check(name in archived, "Missing branch " + name)
        for name in (*profile["current"], *profile["dependencies"]):
            if name not in archived:
                sources(name)
    return archived


def report(profile, archived, *, with_tmp=True, only=None):
    if only is None:
        total = sum(p.stat().st_size for p in ARCHIVE.glob("*.zip"))
        if with_tmp and TMP.exists():
            size = sum(p.stat().st_size for p in safe(TMP, True).rglob("*") if p.is_file())
            print(f"tmp {size / 2**30:.3f} GiB + ZIP {total / 2**30:.3f} GiB = {(size + total) / 2**30:.3f} GiB")
        print(len(archived), "archives,", sum(len(row["hashes"]) for row in archived.values()), "files")
    for name, row in archived.items():
        role = next((kind for kind, runs in profile.items() if name in runs), "archived")
        print(name + ".zip", len(row["hashes"]), "files", f"{row['bytes'] / 2**20:.2f} MiB", role)


def create_one(name, profile):
    """Create a new milestone or recreate a missing archive of a registered version."""
    pins = checksums()
    eligible = name in profile["milestones"] or (name in profile["dependencies"] and name in pins)
    check(ROUND.fullmatch(name) and eligible, name)
    path = safe(ARCHIVE, True) / (name + ".zip")
    if name in pins and path.exists():
        inventory(only=name, full=True, compare=True)
        print("Verified existing archive", path.name)
        return
    paths, hashes = sources(name)
    if not path.exists():
        write_zip(path, name, paths, hashes)
    sha = sha256(path)
    check(inspect_zip(name, sha, full=True)["hashes"] == hashes, path)
    check(sources(name)[1] == hashes, "Source changed during archiving")
    if name in pins:
        check(sha == pins[name], "Recreated archive differs from its registered checksum")
    else:
        check(checksums() == pins, "Archive catalog changed during archiving")
        pins[name] = sha
        safe(TOOLS / "archive_sha256.json").write_bytes(encode(pins))
    print(path.name, sha)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["report", "create", "verify", "standalone"])
    parser.add_argument("--round", help="Operate on only this version folder, e.g. avatar_r200")
    args = parser.parse_args()
    safe(ROOT, True)
    profile = catalog()
    if args.command == "create":
        if not args.round:
            parser.error("create needs --round")
        create_one(args.round, profile)
    else:
        archived = inventory(full=args.command in ("verify", "standalone"),
                             compare=args.command == "verify", only=args.round)
        report(profile, archived, with_tmp=args.command != "standalone", only=args.round)


if __name__ == "__main__":
    main()
