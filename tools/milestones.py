"""Create or verify the character project's explicitly selected milestone ZIPs."""
import argparse
import hashlib
import json
import re
import stat
import zipfile
from concurrent.futures import ThreadPoolExecutor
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
    groups = json.loads(safe(TOOLS / "milestones.json").read_bytes())
    seen = set()
    for key, stages in groups.items():
        check(re.fullmatch("[0-9]{2}_[a-z0-9_]+", key) and stages, key)
        for names in stages.values():
            check(isinstance(names, list) and names, key)
            for name in names:
                check(ROUND.fullmatch(name) and name not in seen, name)
                seen.add(name)
    return groups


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


def process(group, stages, create):
    path = ARCHIVE / (group + ".zip")
    paths = sources(stages)
    if create and not path.exists():
        write_zip(path, paths, stages)
    sha = verify_zip(path, paths, stages)
    print(path.name, len(paths), "files", path.stat().st_size, "bytes", sha, flush=True)
    return sha


def verify_detached(path, stages, expected_sha):
    """Check a ZIP on its own, without requiring a live tmp copy."""
    check(sha256(path) == expected_sha, path)
    with zipfile.ZipFile(path) as z:
        index = json.loads(z.read("INDEX.json"))
        check(index["stages"] == stages, path)
        hashes = index["sha256"]
        check(sorted(z.namelist()) == sorted([*hashes, "INDEX.json"]), path)
        for key, expected in hashes.items():
            with z.open(key) as stream:
                check(digest(stream) == expected, key)
    print(path.name, len(hashes), "files", path.stat().st_size, "bytes", expected_sha)


def verify_comparisons():
    record = json.loads(safe(TOOLS / "comparisons.json").read_bytes())
    verify_detached(ARCHIVE / "06_comparisons.zip", record["stages"], record["sha256"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["create", "verify", "standalone"])
    args = parser.parse_args()
    create = args.command == "create"
    groups = catalog()
    safe(ROOT, True)
    if create:
        ARCHIVE.mkdir(exist_ok=True)
    safe(ARCHIVE, True)
    record = TOOLS / "archive_sha256.json"
    if args.command == "standalone":
        sums = json.loads(safe(record).read_bytes())
        check(groups.keys() == sums.keys(), "Archive catalog changed")
        for group, stages in groups.items():
            verify_detached(ARCHIVE / (group + ".zip"), stages, sums[group])
        verify_comparisons()
        return
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {g: pool.submit(process, g, s, create) for g, s in groups.items()}
        sums = {g: job.result() for g, job in jobs.items()}
    if create and not record.exists():
        with record.open("xb") as out:
            out.write(encode(sums))
    check(json.loads(safe(record).read_bytes()) == sums, "Archive checksum mismatch")
    verify_comparisons()
    print("Verified", len(groups), "milestone ZIPs and 1 comparison ZIP")


if __name__ == "__main__":
    main()
