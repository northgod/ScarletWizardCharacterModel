# 顔の造形を再開するとき

各人の未統合の最新差分を一式ずつ置く。基点は ScarletEchoes 本体のコミット。人物ごとにその基点のきれいな作業ツリーを用意し、本体のルートで対象のパッチに `git apply --check` を通してから `git apply` する。2人の変更先は一部重なるため、別々に復元してから統合する。

| 人物 | 最新差分 | 基点 | 復元範囲 |
| --- | --- | --- | --- |
| ユスティナ | [Justina.patch](Justina.patch) r715 | `ed2dbe15412966229f2d722c797fa0b0586f8cda` | 10ファイル |
| レティシア | [Letizia.patch](Letizia.patch) r718 | `390dbfd234c3cda5caceb9c629ca59cbb1fa3352` | 13ファイル。基点にない `letizia_face.py` 全文と `test_portrait.js` を含む |

レティシアの表情切替とまばたきは `node --test tools/ScarletRenderer/avatar/test_portrait.js` で確認できる。差分を更新するときは基点だけから復元して検証し、このフォルダには最新分だけを置く。
