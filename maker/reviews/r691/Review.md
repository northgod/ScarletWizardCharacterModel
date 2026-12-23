# 四人の喜怒哀楽と発声　r691

[比較ページ](Review.html) ／ [14秒の開閉試演](Expressions.mp4) ／ [原画と閉口](ClosedToModel.png) ／ [開口差分と3D](OpenToModel.png) ／ [メーカー r691](../../build_r691/studio.html)

## 原画を起点にした4人分の資料

[元のキャラクターシート](../../../../../02_Anime/references/character.v3)の各人物の `*_sheet.png` から顔アップを、`*_facs.png` から喜 AU12、怒 AU4、哀 AU15、楽 AU6 を抽出した。AUの割り当ては今回のコマ選択。並びは左上から右下へ喜・怒・哀・楽。4人の顔アップと16コマは原画像とのRGB画素一致を確認した。前版 r686 の独自イラストは旧モデルとの比較に限っている。

| 人物 | 顔アップ | 元絵の4表情 | GPT Image 2.6 の開口差分 | 測定値 |
| --- | --- | --- | --- | --- |
| ユスティナ | [本人](../../references/character_v3_faces_v01/Justina/Portrait.png) | [表情シート](../../references/character_v3_faces_v01/Justina/Closed.png) | [2K](../../references/character_v3_faces_v01/Justina/Open.png) | [座標と曲線](../../references/character_v3_faces_v01/Justina/Design.json) |
| レティシア | [本人](../../references/character_v3_faces_v01/Letizia/Portrait.png) | [表情シート](../../references/character_v3_faces_v01/Letizia/Closed.png) | [2K](../../references/character_v3_faces_v01/Letizia/Open.png) | [座標と曲線](../../references/character_v3_faces_v01/Letizia/Design.json) |
| エリス | [本人](../../references/character_v3_faces_v01/Eris/Portrait.png) | [表情シート](../../references/character_v3_faces_v01/Eris/Closed.png) | [2K](../../references/character_v3_faces_v01/Eris/Open.png) | [座標と曲線](../../references/character_v3_faces_v01/Eris/Design.json) |
| アルヴィナ | [本人](../../references/character_v3_faces_v01/Alvina/Portrait.png) | [表情シート](../../references/character_v3_faces_v01/Alvina/Closed.png) | [2K](../../references/character_v3_faces_v01/Alvina/Open.png) | [座標と曲線](../../references/character_v3_faces_v01/Alvina/Design.v2.json) |

各人の顔アップを第1入力、4コマの原画を第2入力として、GPT Image 2.6 Sunburst に1枚ずつ開口差分を依頼した。受領した画像は各2048×2048。送信文は各画像の隣の `Open.png.prompt.txt`、原画の切り出し座標、入力順、ハッシュ、生成記録は `Record.json` にある。生成で髪や顔の傾き、画角もわずかに変化したため、開口側から採用したのは口の境界と口内の位置関係に限る。

## 造形への反映

- 原画の口線は濃さで重み付けして中心を採り、線が途切れた箇所では閉じた唇だけをつないだ。眉・まぶた・頬は元絵を目視で照合して操作量を決めた。エリスの前髪で見えない目は、見える側の目と共通の動きを使う。
- 開口は各コマの測定窓内で上下の境界を分離した。目の間隔と傾きを目安に正面に戻し、開口内で上歯が占める割合と舌の始まる位置を測った。エリスの目の間隔は顔幅と見えている目からの推定値。口幅と開きは素体の可動範囲に収めた。姿勢や頭部の角度はモデル側のまま。
- 試作ではアルヴィナの「怒」で、浅い上唇を笑顔と誤認して口角が上がった。笑顔専用の補間を AU12・AU6 に限定し、[採用版](../../references/character_v3_faces_v01/Plates.json)ではアルヴィナに `Design.v2.json` を使う。4人の16表情で開いた口角の符号を検査する。
- 口を閉じた状態から全開まで4段階の差分を作り、発音の重みで補間する。メーカーの「顔」→「表情・口パクの試着」で表情を選び、閉口・半開・全開を切り替える。ユスティナの平静と片方の口角だけを上げる皮肉な笑みは残した。

## 検証

[口元の計測結果](Geometry691.json)に、16表情を各7段階で開いた112条件の最大開口、口幅、口角、口腔の接続、両唇音での閉鎖と交差の記録がある。口周辺の検査面で反転、歯・舌と肌の交差、上下歯と舌の相互交差の検出は0件。正面・左右55°で閉口、途中、全開を描画した。発音の途中で両唇音を重ねたときの閉口、まばたきからの復帰、視線の往復も確認した。

| 人物 | 全開時の隙間　喜／怒／哀／楽（mm） | Blender版 | 再読込した表情・発音条件 | 頂点の最大誤差 |
| --- | --- | --- | ---: | ---: |
| [ユスティナ](city/Justina.png) | 14.1／14.0／12.6／17.1 | [r692](../../../justina/face_sheet_r692/avatar.blend) | [95](../../../justina/face_sheet_r692/verified.json) | 0.000424 mm |
| [レティシア](city/Letizia.png) | 14.9／15.0／12.7／18.6 | [r693](../../../letizia/face_sheet_r693/avatar.blend) | [91](../../../letizia/face_sheet_r693/verified.json) | 0.000387 mm |
| [エリス](city/Eris.png) | 9.7／8.0／12.5／15.9 | [r694](../../../eris/face_sheet_r694/avatar.blend) | [91](../../../eris/face_sheet_r694/verified.json) | 0.000376 mm |
| [アルヴィナ](city/Alvina.png) | 14.0／12.2／11.1／17.6 | [r695](../../../alvina/face_sheet_r695/avatar.blend) | [91](../../../alvina/face_sheet_r695/verified.json) | 0.000398 mm |

人物名から市街の独自レンダラーで撮った画像を開ける。撮影条件は [city](city) 内の同名の JSON。動画はメーカーの3D実演で、24fps、336フレーム、無音。Blenderではリグの `Mouth_design` をオンにし、`Face_joy`、`Face_anger`、`Face_sorrow`、`Face_laugh` のいずれかと `Mouth_aa` を0〜1で調整する。動画の動きはBlenderファイルに焼き込んでいない。

制作正本の固定参照は維持した。メーカー実行キットはローカル保存。比較ページと原画、開口差分、計測値、人物別のBlender版を版別管理する。
