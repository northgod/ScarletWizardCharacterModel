# 『緋色の魔法遣い』キャラクターメーカー

ScarletEchoes のルートで次を実行し、表示された `studio.html` を開きます。

```powershell
python -B tools/ScarletRenderer/avatar/studio.py create --project
```

- [characters.json](characters.json) の6人全員が共通のアニメ素体 `turntable_v002` を使います。服で覆われた部分の肌が省略されているため、基本のタンクトップとショートパンツは残ります。
- [Alvina.json](Alvina.json) は身長152 cm、顔と体型が素体の基準値のアルヴィナです。白いボブと赤いインナーカラー、髪飾りを一組にしています。「髪を隠す」で素体の顔を確認できます。
- `IrisSource.png` は既存の2K虹彩です。`IrisUV.bin` と `IrisRGB.bin` は v002 の両眼用に再計算し、画像の出所とハッシュを `IrisRecord.json` に記録しています。`frame_*.png` はコートOFF動画の6方向です。[manifest.json](manifest.json) でカメラ情報と素材を照合します。
- 移行前のアルヴィナと設定はこのリポジトリの Git コミット `b4a9ab3` で凍結しています。旧素体の造形値は旧版のキットで開いてください。

メーカー本体と共通素体は ScarletEchoes、人物設定と専用素材はこの制作リポジトリで管理します。編集画面と書き出しは制作フォルダ直下の `tmp/` に入ります。ブラウザー上の編集は「JSONを保存」で書き出し、継続して使う設定だけをこのフォルダで更新します。
