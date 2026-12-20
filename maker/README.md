# 『緋色の魔法遣い』キャラクターメーカー

[通常版 r505](build_r505/studio.html) ／ [歩走試験版 r506](build_r506/studio.html) ／ [履物と接地の比較・検査記録](reviews/r506/Review.md)

右の「履物と接地」を開き、「接地を試す」でかかとからつま先までの動きを確認できます。靴を替えると履物ごとに設定を呼び戻します。試験版は非商用の歩走確認用です。各版の HTML はローカルの保存ビルドを参照します。

初期設定から原型を再生成する場合は、ScarletEchoes のルートで次を実行し、表示された `studio.html` を開きます。

```powershell
python -B tools/ScarletRenderer/avatar/studio.py create --project
```

- [characters.json](characters.json) の6人全員が共通のアニメ素体 `turntable_v002` を使います。服で覆われた部分の肌が省略されているため、基本のタンクトップとショートパンツは残ります。
- [Alvina.json](Alvina.json) は身長152 cm、顔と体型が素体の基準値のアルヴィナです。白いボブと赤いインナーカラー、髪飾りを一組にしています。「髪を隠す」で素体の顔を確認できます。
- `IrisSource.png` は既存の2K虹彩です。`IrisUV.bin` と `IrisRGB.bin` は v002 の両眼用に再計算し、画像の出所とハッシュを `IrisRecord.json` に記録しています。`frame_*.png` はコートOFF動画の6方向です。[manifest.json](manifest.json) でカメラ情報と素材を照合します。
- 移行前のアルヴィナと設定はこのリポジトリの Git コミット `b4a9ab3` で凍結しています。旧素体の造形値は旧版のキットで開いてください。

メーカー本体と共通素体は ScarletEchoes、人物設定と専用素材はこの制作リポジトリで管理します。編集画面と書き出しは制作フォルダ直下の `tmp/` に入ります。ブラウザー上の編集は「JSONを保存」で書き出し、継続して使う設定だけをこのフォルダで更新します。
