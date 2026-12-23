# ScarletWizardCharacterModel 検証ガイド

『緋色の魔法遣い』の3Dキャラクターを、初めて参加する人や別のLLMが検証するための案内です。造形と動きの判断基準は独自人物レンダラーです。[人物造形の進行とFIX](../../../../.agents/skills/scarletechoes-character-workflow/SKILL.md)に沿って、進捗はキャプチャ画像、動きは連続撮影した動画で返します。ユーザーが自由に視点を変えたり着せ替えたりする場合はキャラクターメーカーを使います。Blenderは他ツールへの中継用で、モデルをFIXして作業を閉じる時点で書き戻します。

## 初めて検証するとき

[実装の出典と利用条件](maker/SOURCES.md) で、参考にした公開資料と、実際に組み込んだデータやライブラリを確認できます。

アストラフォラ市街での描画を検証するときは [r650 の試写と検査条件](maker/reviews/r650/Review.md) と [人物レンダラーの手順](../../../../tools/ScarletRenderer/character/README.md) を参照します。人物の設定と姿勢、街の配置・撮影・照明に分けて調べられます。

親の作業環境では、先に [AGENTS.md](../../../../AGENTS.md) と [制作実行・保存の共通ルール](../../../../common/制作実行・保存の共通ルール.md) を確認します。末尾に [報告用のひな形](#検証の受け渡し) があります。

1. **対象を決める。** 依頼で指定された人物・版・現象を優先します。指定がなければ [メーカーの版一覧](maker/README.md) の冒頭で、通常版、歩き・走りの試験版、対応する比較ページを確認します。番号が最大の版が制作正本とは限りません。
2. **先に自分の目で見る。** 対象版の独自人物レンダラーのキャプチャを確認します。動作は等速で見て、違和感のある場面の前後数コマ、逆側の視点、別の動作を調べます。過去の試験を追うときは下の [r632 の比較ページ](maker/reviews/r632/Review.html) や [横風の反転](maker/reviews/r632/Gust.mp4) も参照できます。
3. **根拠を照合する。** [制作記録](maker/reviews/r632/Review.md) とコマ別の測定値を読みます。画面上の重なり、立体の交差、陰影の変化は分けて報告します。静止画だけで確認した場合は、動きや前後の連続性を「未確認」とします。

検証のみの依頼では、手元の資料の読み取りと結果の報告で完結します。別のLLMへの参加依頼は、モデル・原画・動画を外部サービスに送る許可を含みません。

## フォルダと管理単位

標準配置では下記の **2つのGitリポジトリ** を使います。この文書の相対リンクは `ScarletWizardCharacterModel` からの位置です。単独で取得した場合も、このフォルダ内の比較資料を使えます。上位へのリンクと実装テストには親側の環境が必要です。

```text
ScarletEchoes/                                      親Gitのルート
├─ common/3d/                                       共通素体・制御規格
├─ tools/ScarletRenderer/
│  ├─ avatar/                                       メーカーの実装・仕様・テスト
│  └─ face/                                         顔の造形、共通のパスと参照検査
└─ stories/01_緋色の魔法遣い/
   ├─ 02_Anime/references/character/                 人物設定画
   └─ 06_3D/
      ├─ PRODUCTION_STATUS.md                       3Dの進捗
      ├─ astrafora_city/                            都市の別プロジェクト
      └─ ScarletWizardCharacterModel/               制作Gitのルート、AGENT.md の場所
         ├─ alvina/                                 アルヴィナの制作正本と設定
         ├─ letizia/                                レティシアの版別Blenderと検査記録
         ├─ maker/
         │  ├─ references/                          回転動画・二面図・表情・口形の参照
         │  ├─ deltas/latest/                       未統合の人物別差分と復元手順
         │  ├─ regression/v002/                     回帰テストの固定入力
         │  ├─ softness/                            人物別の肉付きの調整データ
         │  ├─ reviews/r番号/                       比較ページ・動画・計測結果
         │  └─ build_r番号/                         保存済みの実行キット（ローカル）
         ├─ tools/                                  制作履歴・整理用ツール
         └─ archive/                                過去の節目の保存版（ローカル）
```

- **素体と設定画**　[採用素体 v002](../../../../common/3d/anime_base_v002/README.md) と [接地・履物の規格](../../../../common/3d/CHARACTER_CONTROL.md) が基準です。旧原型 v008 は履歴参照用です。[制服の正面・背面](maker/references/turnaround_v01/index.html) は Letizia、Justina、Eris の3人分です。[回転動画の原本7本](maker/references/turntables/) は Git LFS で管理します。旧版の記録にある同名の映像もここから参照します。`seed3d` はローカル資料です。
- **制作の再開**　[顔の最新差分と復元手順](maker/deltas/latest/README.md) に人物ごとの基点を記載しています。制作途中の画像や試行版は含みません。造形の比較には[回帰テストの固定入力](maker/regression/v002/README.md)を使います。
- **人物とキット**　[人物設定](maker/characters.json) と [参照素材の台帳](maker/manifest.json) は共通入力です。対象版の `characters.json` と `manifest.json` を照合し、独自人物レンダラーの撮影には同じ版の `actors.json`、自由視点の確認には `studio.html` を使います。台帳の `run`、`source`、`outputs`、`motionStudy` で版・派生元・ファイルのハッシュ・試験用モーションの有無を確認できます。
- **Blender**　アルヴィナの正本は `alvina/Alvina.blend`。レティシアの [顔と髪の造形版 r593](letizia/face_hair_r593/verified.json) は同じフォルダに `avatar.blend` と `recipe.json` があります。どちらも Blender ファイルは Git LFS 管理です。Web で追加した物理挙動が Blender にも入っているとは限りません。
- **取得範囲**　[制作側の除外設定](.gitignore) により、下記の実行キットは通常のクローンに含まれません。比較ページを共有する場合は、同じ版の動画・画像・CSVを含めてフォルダごと参照します。欠けている版は明記し、別の版で代用した場合は区別します。

## 観察する部位から資料を探す

| 対象 | 比較資料 | 着眼点 |
| --- | --- | --- |
| 回転資料・顔・一房の断面 | [4人の計測表](maker/reviews/turntable_v01/Study.html) ／ [巻き髪の4方向](maker/reviews/turntable_v01/Letizia.png) ／ [測り方と検算](../../../../tools/ScarletRenderer/avatar/TURNTABLE_STUDY.md) | 白のコマで下地を決め、緑の斜めで確かめる。頭部の前後端とレティシアの一房の幅・厚みを追う |
| 体型・姿勢 | [4人の輪郭 r515](maker/reviews/r515/Form.html) | 同じ視点と姿勢で比較し、素体の形、体型設定、関節の補正を切り分ける |
| 歩走と接地 | [全身重心と左右の荷重 r636](maker/reviews/r636/Review.html) ／ [測定条件](maker/reviews/r636/Review.md) | 左着地から50 ms後と滞空中を比較する。重心高は補正後の姿勢、荷重は目標軌道から得た推定値 |
| アルヴィナの顔 | [視線と目尻 r535](maker/reviews/r535/Review.md) ／ [口の開閉 r552](maker/reviews/r552/Review.html) | 正面と左右の斜めから、表情と発音を重ねた途中の輪郭と口内を見る |
| レティシアの髪 | [造形 r592](maker/reviews/r592/Review.html) ／ [衣装との接触 r605](maker/reviews/r605/Review.html) ／ [自重 r624](maker/reviews/r624/Review.html) | 房の中心軸、枝の所属、フードから背中までの隙間を比較する |
| 制服とコート | [コート全体 r576](maker/reviews/r576/Review.html) | 腕を下ろす途中の肩・袖、裾と下の衣装の重なりを斜め後ろからも見る |
| 再生性能 | [計測例 r564](maker/reviews/r564/Evaluation.html) | 端末、描画解像度、逐次計算の条件を揃え、遅いコマと動作を特定する |

## 実例　レティシアの強風試験 r632・r633

この節は検証手順を再現するための固定例です。制作側の記録は `520a630`、親側の実装は `039b747`。ほかの版では測定条件と列名をその版の記録で確認してください。

| 見たいもの | 開く場所 | 条件 |
| --- | --- | --- |
| 同じコマでの新旧比較 | [r632 の比較ページ](maker/reviews/r632/Review.html) | 「前版と比較」は左が r625、右が r633。「横風の反転」は両方とも調整後で、左が斜め後ろ、右が斜め前 |
| 自由視点・姿勢の変更 | `maker/build_r632/studio.html` | 通常版。WebGL 2 対応ブラウザでローカル HTML を開く |
| 歩き・走りの操作 | `maker/build_r633/studio.html` | 非商用の試験版。比較対象は `maker/build_r625/studio.html` |

**実機での操作**　レティシアを選択し、「髪・衣装」で「コートを羽織る」を押します。r633 の初期設定はコートなしです。「物理」「相対風」「慣性」「布・髪の接触補正」を ON、スタイルを「女性的」、速度を等速にします。「歩く」「走る」の双方で、風速 0 と ±12 m/s を比較します。左右は人物本人の基準です。風向の4項目は負の風速で逆方向になり、計8方向を試せます。

- 真横では、もみあげが口元から水平に突き出さないか、フードを越えた髪が背へ戻るかを見ます。斜め後ろでは、広袖が上がる瞬間に内側の枝が表へ突き出さないか、巻き先が袖の中に消えないかを見ます。
- 実行キットの「強風の往復」は自然立ちに切り替わります。歩き・走りを続けたまま風向が変わる記録は比較ページの「横風の反転」で確認します。動画は30 fps収録です。実機の処理速度は別に計測します。
- 部位を切り分けるときは、コートの有無、接触補正、物理の順に一つずつ切り替え、戻して再確認します。描画経路を比べる場合は `studio.html?gpu=off` でも開き、画面の表示で実際の処理経路を確かめます。

### 測定値を再集計する

下の PowerShell は **この文書があるディレクトリから、同じセッションで** 実行します。Git と [定常風のCSV](maker/reviews/r632/Contact.csv)・[反転時のCSV](maker/reviews/r632/Gust.csv) だけで既存の数値を照合できます。

```powershell
$model = (Resolve-Path -LiteralPath '.').ProviderPath
$root = (Resolve-Path -LiteralPath '../../../..').ProviderPath
$av = Join-Path $root 'tools/ScarletRenderer/avatar'
$rev = Join-Path $model 'maker/reviews/r632'
git rev-parse --show-toplevel
git log -1 --oneline -- maker/reviews/r632
Get-ChildItem -LiteralPath $rev -Name
$fixed = Import-Csv -LiteralPath "$rev/Contact.csv"
$gust = Import-Csv -LiteralPath "$rev/Gust.csv"
foreach ($key in 'coat_pairs_r625','coat_pairs_r633','cloth_pairs_r625','cloth_pairs_r633') {
    if ($key -notin $fixed[0].PSObject.Properties.Name) { throw $key }
    $hits = @($fixed | Where-Object { [int]($_.$key) -gt 0 })
    "$key  $($hits.Count) / $($fixed.Count)"
}
if ('cloth_pairs' -notin $gust[0].PSObject.Properties.Name) { throw 'cloth_pairs' }
$hits = @($gust | Where-Object { [int]$_.cloth_pairs -gt 0 })
"gust  $($hits.Count) / $($gust.Count)"
$fixed | Where-Object { $_.wind_deg -eq '225' -and $_.motion -eq 'run' } |
    Sort-Object { [int]$_.new_tip_pairs_r633 } -Descending |
    Select-Object -First 1 frame,new_tip_pairs_r625,new_tip_pairs_r633
```

定常風は歩き33コマと走り23コマを各8方向。髪がコートと交差したコマは 203 → 0、制服を含む衣装全体では 212 → 0（各448コマ）です。反転時は調整後のみで衣装との交差は 0 / 330 コマでした。

**残る問題を見落とさないための例**　左斜め前の風は UI の「右後 → 左前」で −12 m/s、CSV では 225° です。[走りの11コマ目](maker/reviews/r632/Diagonal.jpg)では、風で新たに重なった毛先の三角形の組が 414 → 898 に増えています。これは髪同士の値です。コートとの交差ゼロと両立します。集計だけで立体の交差を独立に再測定したとは言えません。判定対象と除外条件は [測り方](maker/reviews/r632/Review.md) を参照してください。

### 実装を確認する場合

親側の標準配置と Node.js があれば次を実行できます。掲載したコマンドはすべて読み取りと検査用です。テストの失敗、スキップ、環境不足による未実行は区別してください。

```powershell
git -C "$root" rev-parse --show-toplevel
git -C "$root" log -1 --oneline -- tools/ScarletRenderer/avatar
node --test "$av/test_physics.js" "$av/test_gpu_wind.js" "$av/test_draw_plan.js" "$av/test_gpu_pose.js"
if ($LASTEXITCODE -ne 0) { throw 'Node tests' }
```

次は保存済みの r633 と派生元 r632、共通素材、Python と NumPy 等の依存ライブラリが揃った環境用です。CLI の `avatar_r633` は保存済みの `maker/build_r633` に対応します。検証時は Node.js 24.22.1、Python 3.10.11 で実行しました。

```powershell
node "$av/locomotion_check.js" "$model/maker/build_r633/studio.html"
if ($LASTEXITCODE -ne 0) { throw 'locomotion' }
python -B "$av/test_avatar.py" avatar_r633 KitTests.test_letizia KitTests.test_long_hair_binding KitTests.test_letizia_nape KitTests.test_physics
if ($LASTEXITCODE -ne 0) { throw 'kit tests' }
```

上のテストは物理処理、GPU へのデータ受け渡し、モーションと造形の整合を確認します。映像の見栄えや全コマのメッシュ交差は別に評価します。実装を変更した場合、保存済みの HTML には変更が反映されないため、新しい版を作って検証します。

## 実装と資料の探し方

下表のファイルは、親側の [tools/ScarletRenderer/avatar](../../../../tools/ScarletRenderer/avatar/README.md) が起点です。制作側の [tools](tools/README.md) は履歴整理用です。

| 分野 | 主に読むファイル |
| --- | --- |
| キットの生成・読込・書き出し | `studio.py`、`kit.py`、`build_blend.py`、`exchange.py` |
| 体型・関節・足裏 | `anime_rig.py`、`tissue.py`、`flexion.py`、`foot_contact.js` |
| 表情・視線・口 | `emotions.py`、`gaze.js`、`mouth.js` |
| 髪と衣装 | `letizia.py`、`turntable_hair.py`、`academy.py`、`academic_coat.py`、[髪の造形](../../../../tools/ScarletRenderer/avatar/HAIR.md)、[衣装仕様](../../../../tools/ScarletRenderer/avatar/CLOTHING.md) |
| 動き・接触 | [物理仕様](../../../../tools/ScarletRenderer/avatar/PHYSICS.md)、`materials.json`、`physics_binding.py`、`character_physics.js`（CPU）、`gpu_wind.js`（GPU） |
| 画面・描画 | `panel.html`、`viewer.js`、`gpu_pose.js`、`draw_plan.js` |

造形の判断基準は、親側にある [体型と人物設定](../../../../.agents/skills/scarletechoes-character-form/SKILL.md)、[関節の補正シェイプ](../../../../.agents/skills/scarletechoes-corrective-shapes/SKILL.md)、[髪・衣装の曲線](../../../../.agents/skills/scarletechoes-curve-modeling/SKILL.md)、[布と髪の物理](../../../../.agents/skills/scarletechoes-character-physics/SKILL.md) にも記録されています。専用のスキル機能がない環境でも Markdown として読めます。

## 検証の受け渡し

**別のLLMへの依頼例**

> `ScarletWizardCharacterModel/AGENT.md` を読み、レティシアの r625 と r633 を読み取り専用で比較してください。歩きと走りで、巻き先の形、広袖への入り込み、房同士の重なりを確認してください。先に映像から気になるコマを選び、その後で記録と照合してください。ファイルの変更・外部送信は行わず、下の形式で報告してください。

二人で見る場合は、先に独立して気になるコマを挙げ、最後に同じ姿勢と画角で照合します。

```text
依頼と範囲　対象人物、版、比較元、確認したい現象、変更可否
環境　　　　参照資料、実行キット、ブラウザ、CPU/GPU、確認できなかった条件
再現条件　　衣装、動作、速度、風向と風速、視点、コマ番号（1始まり）または時刻
観察　　　　どの部位で何が起き、前後のコマや別視点でどう見えたか
根拠　　　　画像・映像・CSVの列と値・テスト結果。推測と実測を分ける
判断　　　　採用可／要調整／未確認。影響範囲と次に試す条件
```

## 作業範囲と保存

- この案内は検証の入口です。[物語の指示](../../AGENTS.md) も参照してください。進捗は [3D](../PRODUCTION_STATUS.md) と [物語](../../02_Anime/storyboards/PRODUCTION_STATUS.md) を確認し、完了した範囲は読み取り専用とします。
- 変更依頼がある場合は、両リポジトリの変更状況と対象版を確認し、既存の制作正本や検証記録を上書きせず、新しい版で検証します。作業用ラウンドは [一時資材の規則](../../../../common/一時資材と永続資材の分離・破棄ルール.md) と [管理ツール](../../../../tools/tmp-janitor/README.md) に従い、`begin` で開始、残すものは決めた時点で `keep`、最後に `end`。生成・委任の前に [モデル割り当て表](../../../../common/model_assignment.md) を確認します。
- 歩走試験版とその映像は [Bandai Namco Research Motiondataset-2](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) の動作を体格に合わせて加工・ループ化した非商用検証用です。© 2022 Bandai Namco Research Inc.　[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。
