# 『緋色の魔法遣い』キャラクターメーカー

[通常版 r520](build_r520/studio.html) ／ [歩走試験版 r521・非商用](build_r521/studio.html) ／ [再生速度と表示の検証](reviews/r520/Review.md)

制服ブラウスの内側に隠れる面と、動作中に変形させる頂点を着用状態に合わせて切り替えます。見える部分の精細度と衣装の接触判定を保ちます。服を脱ぐか「素体で確認」を選ぶと、その服の下の面を再び描画します。

### 従来の保存版

[通常版 r515](build_r515/studio.html) ／ [歩走試験版 r516](build_r516/studio.html) ／ [4人の立ち姿を前版と比較](reviews/r515/Form.html) ／ [原作の描写と造形の根拠](reviews/r515/Review.md)

アルヴィナの[制作正本](../alvina/Alvina.blend)と[再編集用の人物設定](../alvina/Alvina.json)は、通常版 r515 から書き出した r518。身長152 cm、腕・腰・脚の丸みは36、脇腹の厚みは6。Blender では `Figure.Alvina` の `AcademicCoat` でコートを着脱できます。歩走試験用のモーションは含みません。正本の Blender ファイルは Git LFS で管理します。

正本を開き直し、[コート着用](reviews/r518/Alvina.png)と[制服のみ](reviews/r518/AlvinaUniform.png)を同じ画角でレンダリングしました。保存時はコート着用のTポーズです。

「素体で確認」を選び、「体型」の「筋肉と皮下の丸み」を開きます。「丸みだけ原型に戻す」は筋肉の張りを維持し、腕・腰・脚の丸みと脇腹の厚みを0に戻します。「肉付きを原型に戻す」は筋肉も含む6項目を0に、「人物の初期値に戻す」は選択中の人物の初期値に戻します。[操作画面](reviews/r515/Maker.png) ／ [4人の初期値の差分](softness/r515.json)

読み込んだJSONの値は0を含めて保持されます。6項目のない古いJSONはすべて0で読み込みます。

[筋肉の張りを調整した通常版 r511](build_r511/studio.html) ／ [歩走試験版 r512](build_r512/studio.html) ／ [筋肉と屈曲補正の記録](reviews/r511/Review.md)

[前の通常版 r505](build_r505/studio.html) ／ [前の歩走試験版 r506](build_r506/studio.html) ／ [履物と接地の比較・検査記録](reviews/r506/Review.md)

右の「履物と接地」を開き、「接地を試す」でかかとからつま先までの動きを確認できます。靴を替えると履物ごとに設定を呼び戻します。試験版は非商用の歩走確認用です。各版の HTML はローカルの保存ビルドを参照します。

下記のコマンドは初期設定から原型を再生成する場合に使います。今回の肉付きと屈曲補正を引き継ぐ場合は、通常版 r515 のキットを使います。

```powershell
python -B tools/ScarletRenderer/avatar/studio.py create --project
```

- [characters.json](characters.json) の6人全員が共通のアニメ素体 `turntable_v002` を使います。服で覆われた部分の肌が省略されているため、基本のタンクトップとショートパンツは残ります。
- このフォルダの [Alvina.json](Alvina.json) はアニメ素体への移行当時の初期値です。現在の制作正本と同じ体型や装備で再開するときは、通常版 r515 で [alvina/Alvina.json](../alvina/Alvina.json) を読み込みます。
- `IrisSource.png` は既存の2K虹彩です。`IrisUV.bin` と `IrisRGB.bin` は v002 の両眼用に再計算し、画像の出所とハッシュを `IrisRecord.json` に記録しています。`frame_*.png` はコートOFF動画の6方向です。[manifest.json](manifest.json) でカメラ情報と素材を照合します。
- 移行前のアルヴィナと設定はこのリポジトリの Git コミット `b4a9ab3` で凍結しています。旧素体の造形値は旧版のキットで開いてください。

メーカー本体と共通素体は ScarletEchoes、人物設定と専用素材はこの制作リポジトリで管理します。ブラウザー上の編集は「JSONを保存」で書き出し、継続して使う設定だけをこのフォルダで更新します。
