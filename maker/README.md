# 『緋色の魔法遣い』キャラクターメーカー

ScarletEchoes のルートから次のコマンドを実行し、出力された `studio.html` を開きます。

```powershell
python -B tools/ScarletRenderer/avatar/studio.py create --project
```

- [characters.json](characters.json) は起動時の6人分の設定です。アルヴィナは髪を付ける前の `sculpt_r25` から始まります。
- [Alvina.json](Alvina.json) は `avatar_r28` で調整したアルヴィナの設定です。画面下の「設定の読み込み・別の人物として編集」で選び、「設定を反映」を押すと同じ値に戻せます。
- `IrisSource.png`、`IrisUV.bin`、`IrisRGB.bin`、`IrisRecord.json` は虹彩の素材一式です。`frame_*.png` はコートOFF動画から取り込んだ6方向の顔です。カメラ情報と素材の確認用ハッシュは [manifest.json](manifest.json) にあります。

メーカー本体と共通素体は ScarletEchoes、人物設定と専用素材はこの制作リポジトリで管理します。他の3人の設定画は物語リポジトリの `02_Anime/references/character/` を参照します。再生成した編集画面と書き出しは制作フォルダ直下の `tmp/` に入ります。ブラウザー上の編集は「JSONを保存」で書き出し、継続して使う設定だけをこのフォルダで更新します。
