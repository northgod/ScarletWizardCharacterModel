# キャラクターモデルの制作履歴

`ScarletWizardCharacterModel` のフォルダを基準に記載。共通の[破棄ルール](../../../../../common/一時資材と永続資材の分離・破棄ルール.md)と[整理ツールの契約](../../../../../tools/tmp-janitor/README.md)に従う。

## 保存した版を開く

`archive/` はローカル保存で Git 管理外。マイルストーンの[収録表](milestones.json)と[ZIP の SHA-256](archive_sha256.json)は Git で管理する。5 本で 141 ラウンド。元のラウンドも保護している。

| ZIP | ラウンド数 | 主な内容 |
|---|---:|---|
| 01_face_maker.zip | 37 | 顔の造形と虹彩、髪のない顔を使うメーカー、群衆配置、共通の陰影 |
| 02_bob_v008.zip | 44 | 旧素体の白ボブ、分け目、毛流れと分岐、旧版の比較 |
| 03_anime_v002.zip | 22 | アニメ素体への移行、Seed3D との比較、輪郭補正 |
| 04_wig.zip | 18 | かつら、房の分解、手直し前後の四面図、検証素材 |
| 05_finish.zip | 20 | 耳掛け、裏面の赤、分け目、毛先、比較画面、Blender と VRM |
| 06_comparisons.zip | 2 | [補足比較](comparisons.json)。中間版のうち独自の形状を持つ r69・r128 を保全 |

ZIP ごとに `INDEX.json` がある。外部の作業場所へ展開し、各 ZIP の `tmp/` を同じ階層にそろえる。各 `INDEX.json` は ZIP 内で確認し、別の ZIP の索引で上書きしない。元の制作フォルダには上書き展開しない。

- 最新の比較は `tmp/avatar_r241/index.html`。メーカーは `avatar_r238/studio.html`、17 視点は r239、Blender・VRM は r240。
- 比較画面は過去版の画像も読む。特に r159・164・201・219・239 と r134 の参照画像を維持する。最新キットの検査には r124・127・218 も必要。
- 旧素体の `sculpt_r25` はキャラクター側 Git の `40d7f4e` の原型に対応する。現行の `alvina/Alvina.blend` とは異なる。原画、コート動画、外部の制作環境やリポジトリ全体は収録対象外。
- r69 は r70 と同じ三角形構成で、左横髪の 618 頂点のみ 0.001 mm を超える位置差があった。最大 2.716 mm。r128 はかつらの修正方式を試した初版で、r129 と比較して横髪で最大約 15 mm の差があった。どちらも元のキット全体を補足に収録した。
- r103 の診断では左右の頬と左襟足の分岐が自己交差し、r106 で更新。r123 は襟足中央の長さが v002 の上限を超えたため棄却した。記録値は `nape_to_hair_ratio = 0.07410991`。

## 照合

```powershell
python -B tools/milestones.py standalone
python -B tools/milestones.py verify
python -B tools/test_history.py
```

`standalone` は元ラウンドを読まず、ZIP 本体と展開した全項目のハッシュを確認する。`verify` はマイルストーンの元ファイル、台帳と ZIP の一致も検証する。`create` は未作成のマイルストーン ZIP だけを排他的に作成して同じ検証を行う。既存 ZIP を置き換えない。補足 ZIP は元の版が整理対象のため、検証だけを行う。

## 整理

[進捗表](../../PRODUCTION_STATUS.md)の制作単位 `reviewed_to_r238` に対応する。[評価済み中間版](reviewed_to_r238.json)に、個別のラウンド名と制作時の manifest.json の SHA-256 を固定した。番号の範囲からは判定しない。未登録、リンク、制作記録参照、追加・不足・変更、残す版の台帳からの参照があればラウンドごと保留する。通常の監査では中間版も保留する。ZIP は単体ファイルの永続複製として申告しない。

以下は親リポジトリのルートから実行する。初めに `audit` で調査する。計画はユーザーが指定した完了単位と破棄指示がそろった場合だけ作成する。既存の未実行計画は上書きしない。

```powershell
$project = 'stories/01_緋色の魔法遣い/06_3D/ScarletWizardCharacterModel'
python -B tools/tmp-janitor/janitor.py audit $project --json
python -B tools/tmp-janitor/janitor.py plan $project --unit reviewed_to_r238 --tmp-only --release-hold
```

`tools/janitor_classifier.py` は標準入力を受けて判定を返すだけ。実行は計画の内容とハッシュをユーザーが確認し、未複製分も含めて承認した場合に限り、共通の `janitor.py execute` にそのハッシュと `--tmp-only` を渡す。実行履歴は `tmp/_janitor/`。保護する最新ラウンドは常に残す。採番は現存する工程ごとの最大番号の続きになる。

今後の節目は新しい ZIP 名と制作単位で扱う。比較画面で番号を組み立てている参照は台帳だけでは検出できないため、収録表に明記して照合する。旧版の台帳を後続版の整理に流用しない。
