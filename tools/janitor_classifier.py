"""Read-only tmp-janitor delegate. Only whole, explicitly reviewed runs qualify."""
import json
from pathlib import Path
import re
import sys
import zipfile
from collections import defaultdict

from milestones import ARCHIVE, ROOT, ROUND, TMP, TOOLS, catalog, check, safe, sha256

INTERFACE = "tmp-janitor-classifier/1"
UNIT = "reviewed_to_r238"


def reviewed():
    stages = json.loads(safe(TOOLS / (UNIT + ".json")).read_bytes())
    pins = {}
    for stage, rows in stages.items():
        for name, sha in rows.items():
            check(ROUND.fullmatch(name) and name not in pins and re.fullmatch("[a-f0-9]{64}", sha), name)
            pins[name] = (sha, stage)
    return pins


def check_archives(groups):
    """A prerequisite for release, never a claim of a byte-identical loose copy."""
    safe(ARCHIVE, True)
    sums = json.loads(safe(TOOLS / "archive_sha256.json").read_bytes())
    check(groups.keys() == sums.keys(), "Archive catalog changed")
    for group, stages in groups.items():
        path = ARCHIVE / (group + ".zip")
        check(sha256(path) == sums[group], path)
        with zipfile.ZipFile(path) as z:
            check(json.loads(z.read("INDEX.json"))["stages"] == stages, group)


def check_round(name, rows, pin):
    """Reject additions, omissions, changed content, links and partial scope."""
    check(ROUND.fullmatch(name), name)
    check(all(not r["symlink"] and not r["record_ref"] for r in rows), "リンクまたは制作記録の参照あり")
    folder = safe(TMP / name, True)
    manifest = folder / "manifest.json"
    check(sha256(manifest) == pin, "制作時の台帳から変更あり")
    m = json.loads(manifest.read_bytes())
    outputs = m["outputs"]
    check(m["run"] == name and outputs and "manifest.json" not in outputs, "台帳不正")
    names = set(outputs) | {"manifest.json"}
    check(names == {p.name for p in folder.iterdir()}, "未記録の追加ファイルまたは不足あり")
    check({r["path"] for r in rows} == {name + "/" + n for n in names}, "ラウンドの一部のみ")
    for leaf, expected in outputs.items():
        check(sha256(folder / leaf) == expected, "出力の変更あり " + leaf)


def referenced_runs(candidates):
    """Protect dependencies, even in an unselected or newly added round."""
    dependencies = set()
    for folder in TMP.iterdir():
        if not ROUND.fullmatch(folder.name) or folder.name in candidates:
            continue
        manifest = safe(folder, True) / "manifest.json"
        if manifest.exists():
            text = safe(manifest).read_text(encoding="utf-8")
            dependencies.update(re.findall(r"(?:avatar|sculpt|face)_r[0-9]{2,5}\b", text))
    return dependencies & candidates


def respond(req):
    check(req["interface"] == INTERFACE and req["write_policy"] == "none"
          and req["mode"] in ("audit", "plan") and req["project_key"] == "ScarletWizardCharacterModel"
          and Path(req["folder"]) == ROOT and Path(req["tmp"]) == TMP, "Wrong interface or project")
    safe(ROOT, True)
    safe(TMP, True)
    groups, pins = catalog(), reviewed()
    protected = {n: title for group in groups.values() for title, names in group.items() for n in names}
    batches = defaultdict(list)
    for item in req["items"]:
        batches[item["path"].split("/", 1)[0]].append(item)
    reasons = {}
    valid = set()
    allowed = req["mode"] == "audit" or (req["unit"] == UNIT and req["tmp_only"] is True)
    for name, rows in batches.items():
        if name in protected:
            reasons[name] = "マイルストーンと依存物　" + protected[name]
        elif name not in pins:
            reasons[name] = "原資料、未登録または評価記録が不完全な版"
        elif not allowed:
            reasons[name] = "対象の制作単位と --tmp-only が必要"
        elif req["release_hold"] is not True:
            reasons[name] = "一括保留。未複製の出力を含む中間版の整理には別途確認が必要"
        else:
            try:
                check_round(name, rows, pins[name][0])
            except (ValueError, KeyError, OSError, TypeError) as exc:
                reasons[name] = "ラウンドを保留　" + str(exc)
            else:
                valid.add(name)
                reasons[name] = pins[name][1]
    if valid:
        check_archives(groups)
        while used := referenced_runs(valid):
            for name in used:
                reasons[name] = "残す版の台帳から参照あり"
            valid -= used
    return {"interface": INTERFACE, "items": [
        {"path": row["path"], "action": "delete" if name in valid else "hold", "reason": reasons[name]}
        for name, rows in batches.items() for row in rows
    ]}


if __name__ == "__main__":
    result = respond(json.load(sys.stdin.buffer))
    sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False).encode("utf-8"))
