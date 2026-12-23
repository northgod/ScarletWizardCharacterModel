# キャラクターメーカーの回帰テスト用データ

[regression_inputs.py](../../../../../../../tools/ScarletRenderer/avatar/regression_inputs.py) が [Samples.json](Samples.json) から比較に必要な項目だけを読み込む。形状の比較には当時の頂点、三角形、色、素材区分を使う。素体と虹彩、初期の人物設定は共通資材を参照する。

| 比較するもの | 入力 |
| --- | --- |
| 旧素体の顔 | sculpt_r25 の制御値 `LegacyControls.json` |
| 白ボブ | r124 の装着形状、r127 の四面図とフレーム、r254 の彩色原画、r256 の彩色前の毛束とガイド |
| 制服 | r258 の着用前の設定、r272 の原画と各部の布地の対応 |
| 手指、スカート、強風 | r336、r349、r360 の形状再構成に必要な設定。共通の彩色済み毛束と布地のデータは一度だけ保存 |

本体のリポジトリ直下で以下を実行する。対象の実行キットとその直前のキットはローカルに用意する。過去の比較用の実行キットを一つずつ展開する必要はない。

```powershell
python -B tools/ScarletRenderer/avatar/test_avatar.py avatar_r691 Rules.test_wig_study KitTests.test_academy KitTests.test_open_hand KitTests.test_drape KitTests.test_crosswind KitTests.test_scope
```
