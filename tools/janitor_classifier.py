"""Read-only tmp-janitor delegate. Only whole, explicitly reviewed runs qualify."""
import json
from pathlib import Path
import re
import sys
from collections import defaultdict

from milestones import ROOT, ROUND, TMP, TOOLS, catalog, check, inventory, safe, sha256

INTERFACE = "tmp-janitor-classifier/1"
FINISHED = frozenset({"reviewed_to_r238", "documented_history_v1"})


def reviewed(unit):
    """A completed unit is historical evidence, even if its runs are restored later."""
    if not unit or unit in FINISHED or not re.fullmatch("[a-z][a-z0-9_]{0,63}", unit):
        return {}
    ledger = TOOLS / ("pending_" + unit + ".json")
    if not ledger.is_file():
        return {}
    results = TMP / "_janitor"
    if results.exists():
        for path in safe(results, True).glob("*_result.json"):
            if json.loads(safe(path).read_bytes()).get("unit") == unit:
                return {}
    stages = json.loads(safe(ledger).read_bytes())
    pins = {}
    for stage, rows in stages.items():
        for name, record in rows.items():
            note = None
            if isinstance(record, dict):
                check(set(record) == {"manifest", "learning"}, name)
                note = record["learning"]
                check(isinstance(note, str) and note.strip(), "Missing recorded finding")
                sha = record["manifest"]
            else:
                sha = record
            check(ROUND.fullmatch(name) and name not in pins and re.fullmatch("[a-f0-9]{64}", sha), name)
            pins[name] = (sha, stage, note)
    return pins


def check_round(name, rows, pin, archived):
    """Reject additions, omissions, changed content, links and partial scope."""
    check(ROUND.fullmatch(name), name)
    check(all(not r["symlink"] and not r["record_ref"] for r in rows), "リンクまたは制作記録の参照あり")
    folder = safe(TMP / name, True)
    manifest = folder / "manifest.json"
    check(sha256(manifest) == pin, "制作時の台帳から変更あり")
    m = json.loads(manifest.read_bytes())
    outputs = m["outputs"]
    check(m["run"] == name and outputs and "manifest.json" not in outputs, "台帳不正")
    if archived is not None:
        check(archived.get(name, {}).get("hashes") == {**outputs, "manifest.json": pin},
              "既存ZIPと収録内容が一致しない")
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
        for source in safe(folder, True).iterdir():
            if source.suffix.lower() in (".json", ".js", ".html", ".md", ".txt"):
                data = safe(source).read_bytes()
                for prefix in (b"avatar_r", b"sculpt_r", b"face_r"):
                    if prefix in data:
                        dependencies.update(n.decode() for n in re.findall(prefix + rb"[0-9]{2,5}(?![0-9])", data))
    return dependencies & candidates


def respond(req):
    check(req["interface"] == INTERFACE and req["write_policy"] == "none"
          and req["mode"] in ("audit", "plan") and req["project_key"] == "ScarletWizardCharacterModel"
          and Path(req["folder"]) == ROOT and Path(req["tmp"]) == TMP, "Wrong interface or project")
    safe(ROOT, True)
    safe(TMP, True)
    groups, pins = catalog(), reviewed(req.get("unit"))
    protected = {name: reason for section in groups.values() for name, reason in section.items()}
    check(not protected.keys() & pins.keys(), "Conflicting retirement and retention records")
    archived = None
    batches = defaultdict(list)
    for item in req["items"]:
        batches[item["path"].split("/", 1)[0]].append(item)
    reasons = {}
    valid = set()
    allowed = req["mode"] == "audit" or (req.get("unit") and req["tmp_only"] is True)
    for name, rows in batches.items():
        if name in protected:
            reasons[name] = "節目・現行・参照元を保護　" + protected[name]
        elif name not in pins:
            reasons[name] = "原資料、未登録または評価記録が不完全な版"
        elif not allowed:
            reasons[name] = "対象の制作単位と --tmp-only が必要"
        elif req["release_hold"] is not True:
            reasons[name] = "一括保留。未複製の出力を含む中間版の整理には別途確認が必要"
        else:
            digest, reason, note = pins[name]
            if note is None and archived is None:
                archived = inventory()
            try:
                check_round(name, rows, digest, archived if note is None else None)
            except (ValueError, KeyError, OSError, TypeError) as exc:
                reasons[name] = "ラウンドを保留　" + str(exc)
            else:
                valid.add(name)
                reasons[name] = reason + ("　記録済み・復元用ZIPなし　" + note if note else "　既存ZIPと一致")
    if valid:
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
