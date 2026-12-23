# キャラクターメーカーと人物レンダラーの出典

[版一覧](README.md) ／ [物理仕様](../../../../../tools/ScarletRenderer/avatar/PHYSICS.md) ／ [市街での撮影手順](../../../../../tools/ScarletRenderer/character/README.md)

2026年12月22日確認。対象は『緋色の魔法遣い』の人物造形・制御と、アストラフォラへの接続試験 r653 まで。実装の確認時点は親 Git `390dbfd`、人物 Git `1f975bb`。各版の制作記録と変更履歴から、参考にした手法、実際に加工したデータ、組み込んだライブラリを分けた。リンクに固定した上流版は今回の照合先。制作時の参照版が未記録の場合は、当時の版とは断定しない。実装への相対リンクは [標準のフォルダ配置](../AGENT.md#フォルダと管理単位)で開ける。

| 使用区分 | 出典 | このプロジェクトでの用途 |
| --- | --- | --- |
| 手法を参考に実装 | [ThreadFit](https://github.com/ycwdjb599-hub/ThreadFit) | r556・r557 の人物の移動に伴う外力、裾の自己接触、重ね着の補正 |
| 解説を参考に実装 | [Gait Motion Lab](https://github.com/na-bey/gait-motion-lab) | r636 の歩走時の全身重心と荷重の評価・補正 |
| 加工データを使用 | [Bandai Namco Research Motiondataset-2](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/74ead3ba1ae4696404e6086233779f60de8bf9ef/dataset/Bandai-Namco-Research-Motiondataset-2/README.md) | 歩走試験とその映像。非商用の検証用 |
| 公開仕様を参照 | [glTF 2.0](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html)・[VRM 1.0](https://github.com/vrm-c/vrm-specification/blob/94e82dd346fa6cf0337c4421728640e5252dd38e/specification/VRMC_vrm-1.0/README.md) | GLB と VRM の出力、骨の対応付け |
| 市街側でリンク・同梱 | [Jolt Physics](https://github.com/jrouwe/JoltPhysics)・[Steam Audio](https://github.com/ValveSoftware/steam-audio/releases/tag/v4.8.1) | 人物を市街で撮影する試験ビルドの依存物 |

## ThreadFit と布の接触

**ycwdjb599-hub / ThreadFit**　© 2026 ThreadFit contributors。[コードの MIT ライセンス](https://github.com/ycwdjb599-hub/ThreadFit/blob/67181f62510d3e331943fadc99df3eb981a05f3b/LICENSE) ／ [AC03 素材の個別条件](https://github.com/ycwdjb599-hub/ThreadFit/blob/67181f62510d3e331943fadc99df3eb981a05f3b/examples/ac03/sample/SAMPLE.md) ／ [WASM の第三者表示](https://github.com/ycwdjb599-hub/ThreadFit/blob/67181f62510d3e331943fadc99df3eb981a05f3b/THIRD-PARTY.txt)

[制作記録 r556・r557](reviews/r556/Review.md) と親 Git `8f12c12` を照合。既存の JavaScript と WebGL の物理処理を拡張した。ThreadFit 本体の組み込みやコード転用の記録は見つからない。AC03 の衣装・人体・動作・衝突データ・描画はコードの MIT の対象外で、試作には使っていない。

| 取り入れた考え方 | 上流の照合箇所（0.4.0-rc.5） | こちらの実装と適用範囲 |
| --- | --- | --- |
| 相対風と慣性 | [移動・旋回時の入力](https://github.com/ycwdjb599-hub/ThreadFit/blob/86bfe66fdc68c14f5b1c242f3240ece11d40c523/ThreadFit/runtime/src/Flow.cpp#L668-L689) | [`FrameMotion` と `external`](../../../../../tools/ScarletRenderer/avatar/character_physics.js) で人物の速度・角速度、ガイドの動きと環境風を分ける。発進、急停止、旋回を布と髪に反映。 |
| 同じ布の折れ返り | [自己接触](https://github.com/ycwdjb599-hub/ThreadFit/blob/86bfe66fdc68c14f5b1c242f3240ece11d40c523/ThreadFit/runtime/src/Self.inl) | [`selfContact`](../../../../../tools/ScarletRenderer/avatar/character_physics.js) と [GPU の `folds`](../../../../../tools/ScarletRenderer/avatar/gpu_wind.js) が隣接しない制御点を離す。[コートの型紙](../../../../../tools/ScarletRenderer/avatar/academic_coat.py)では自由な裾に 10 mm を指定。プリーツや袖口の意図した折り返しは除く。 |
| 内層から外層への支持と仕上げ | [型紙の対応付け](https://github.com/ycwdjb599-hub/ThreadFit/blob/86bfe66fdc68c14f5b1c242f3240ece11d40c523/ThreadFit/docs/LAYERS.md)・[接触の検査](https://github.com/ycwdjb599-hub/ThreadFit/blob/86bfe66fdc68c14f5b1c242f3240ece11d40c523/ThreadFit/docs/CONTACT.md) | [`interactions`](../../../../../tools/ScarletRenderer/avatar/physics_binding.py) に重ね順を記録。プリーツ復元後に [`ShellContact`](../../../../../tools/ScarletRenderer/avatar/character_physics.js) と [GPU の `shellFit`](../../../../../tools/ScarletRenderer/avatar/gpu_wind.js) がスカートの高さ・方位別の外周からコート側を補正。目標の余裕は 1.6 mm、補正上限は 10 mm。 |

数値はこの型紙用の設定。裾の自己接触と衣服間の補正は、身体との接触とは別に評価する。**脚のカプセル、手や袖の支持面、内衣の断面は ThreadFit の調査前から実装済み**（[r360 の検査手順](../../../../../tools/ScarletRenderer/avatar/PHYSICS.md#r360-の強風試験と衣服の重なり)、親 Git `c9dbb03`）。[コート各部の縫合](reviews/r576/Review.md) と [長い髪の接触](reviews/r605/Review.md) は後続の開発。いずれも全三角形の連続衝突を保証するものではない。

### 更新の照合と r654 の身体接触

- **身体との接触精度**　[上流の重ね着の解説](https://github.com/ycwdjb599-hub/ThreadFit/blob/67181f62510d3e331943fadc99df3eb981a05f3b/ThreadFit/docs/ORDERED.md)には、動くカプセルを身体の基本形に使い、必要な範囲に肌の三角形を加える方法がある。同じ計算ステップ内で内側の布の形を外側の支えに使い、最後に描画用の三角形の交差とカプセルへの食い込みを別々に測る。上流の例でも、三角形の検査だけでは曲面への浅い貫通を見落とした。
- **2026年12月23日追記**　[r654 の比較](reviews/r654/Review.md)で、既存のカプセルと支持面に[復元後の布と肌の局所補正](../../../../../tools/ScarletRenderer/avatar/skin_contact.js)を組み合わせた。独自人物レンダラーで使用。ThreadFit の上記設計を参考に、型紙上の対応点と三角形の探索木を使って独自に実装した。上流のコード、AC03 の資材、部分休止処理は取り込んでいない。[別系統の検査](../../../../../tools/ScarletRenderer/character/contact_metrics.cpp)で肌との交差と食い込みの深さを計測。動作は r650 の非商用試験データを使用した。
- **更新の範囲**　[rc.5 の解説](https://github.com/ycwdjb599-hub/ThreadFit/blob/86bfe66fdc68c14f5b1c242f3240ece11d40c523/ThreadFit/docs/ORDERED.md)と rc.6 で `ORDERED.md`、`CONTACT.md`、`LAYERS.md` の内容は一致した。[2026年12月22日の変更](https://github.com/ycwdjb599-hub/ThreadFit/commit/67181f62510d3e331943fadc99df3eb981a05f3b)では、入力や支持面が変わった際の再計算、[CPU の部分休止と Unity GPU での伸びの再検査の省略](https://github.com/ycwdjb599-hub/ThreadFit/blob/67181f62510d3e331943fadc99df3eb981a05f3b/ThreadFit/docs/LOCAL_SLEEP.ja.md)を確認した。[身体のカプセルが変わった場合は休止を許さない判定](https://github.com/ycwdjb599-hub/ThreadFit/blob/67181f62510d3e331943fadc99df3eb981a05f3b/ThreadFit/runtime/src/Flow.cpp#L716-L735)がある。衝突精度がどれだけ向上したかはこの差分からは判定できない。rc.6 の変更は未導入。

## 歩行・走行の制御と動作データ

**na-bey / gait-motion-lab**　© 2026 Gait Motion contributors。[MIT](https://github.com/na-bey/gait-motion-lab/blob/ff9599b90a14a932f018c80e59bf910113df4df5/LICENSE) ／ [著者の参照資料](https://github.com/na-bey/gait-motion-lab/blob/ff9599b90a14a932f018c80e59bf910113df4df5/SOURCES.md)

[なべさんの投稿](https://x.com/nabe_ai_dev_pt/status/2135025955135721672)と[力学解説の第5節](https://github.com/na-bey/gait-motion-lab/blob/ff9599b90a14a932f018c80e59bf910113df4df5/MECHANICS.md#L95-L147)を参考に、着地、荷重のピーク、膝の最大屈曲、全身重心の最低点を区別した。[r636 の記録](reviews/r636/Review.md)と親 Git `bda817c` に対応。[全身重心](../../../../../tools/ScarletRenderer/avatar/gait_balance.js)は自作リグの16部位と体型から求め、[足の接地](../../../../../tools/ScarletRenderer/avatar/foot_contact.js)を維持する。対象は平地の周期動作。荷重は推定値。元の教材の別骨格の角度や荷重値は目標に使っていない。[靴や裸足への対応](reviews/r499/Review.md)はこの参照より前の実装。

**Bandai Namco Research Motiondataset-2**　© 2022 Bandai Namco Research Inc. ／ [配布元のライセンス](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/74ead3ba1ae4696404e6086233779f60de8bf9ef/dataset/Bandai-Namco-Research-Motiondataset-2/LICENSE) ／ [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) ／ [関連論文](https://arxiv.org/abs/2306.08861)

- [使用テイクと抽出範囲](../../../../../tools/ScarletRenderer/avatar/README.md#r427-の歩行走行の試着)は歩行・走行それぞれ normal、feminine、youthful、masculine の計8本。手元の BVH 全8本と [`locomotion.py` の SHA-256](../../../../../tools/ScarletRenderer/avatar/locomotion.py)を照合した。1周期の切り出し、体型に合わせた骨格変換、ループ化、接地補正を行い、試験に応じて重心も補正した。
- **動作を含む版とその映像は非商用の検証用**。確認した `manifest.json` では r557・r633・r636・r650 に `motionStudy` があり、r556・r632・r653 にはない。[市街の歩行試験 r650](reviews/r650/Review.md) は [`walk_feminine` を使用](reviews/r650/Walk.json)。[四人の静止造形 r653](reviews/r653/Review.md) は外部の歩走データを含まない。再利用時は対象版と映像で使った動作を照合する。

## ファイル出力と市街の依存物

| 出典と版 | 利用箇所 |
| --- | --- |
| Khronos Group の glTF 2.0 と VRM Consortium の [`VRMC_vrm` 1.0](https://github.com/vrm-c/vrm-specification/blob/94e82dd346fa6cf0337c4421728640e5252dd38e/specification/VRMC_vrm-1.0/README.md) | [`exchange.py`](../../../../../tools/ScarletRenderer/avatar/exchange.py) で GLB を構成し、VRM に人型51ボーンとメタ情報を出力。[SpringBone 1.0](https://github.com/vrm-c/vrm-specification/blob/94e82dd346fa6cf0337c4421728640e5252dd38e/specification/VRMC_springBone-1.0/README.md) は [髪の設計資料](../../../../../tools/ScarletRenderer/avatar/HAIR.md)での参照。独自の布・髪の物理を VRM に出力する機能は未実装。 |
| Jorrit Rouwe / [Jolt Physics `cf16769` の MIT 表示](https://github.com/jrouwe/JoltPhysics/blob/cf16769bb0ede9c45d57d06068ff0689e9702f5c/LICENSE) | [市街で固定した取得版](../../astrafora_city/renderer/FetchJolt.ps1)を[人物対応ビルド](../../astrafora_city/renderer/characters/Build.ps1)でリンク。[市街側の著作権表示](../../astrafora_city/renderer/Physics/Jolt-LICENSE.txt)。人物の布は専用の制御器が解く。 |
| Valve / Steam Audio 4.8.1 ／ [Apache-2.0](https://github.com/ValveSoftware/steam-audio/blob/v4.8.1/LICENSE.md) | [市街の音響用 SDK 取得処理](../../astrafora_city/tools/steam_audio.py)と[配備手順](../../astrafora_city/renderer/characters/README.md)。人物対応 build_r01 に `phonon.dll`、`SteamAudio-LICENSE.txt`、`SteamAudio-THIRDPARTY.md` を同梱。 |

## 関連する論文・技術資料

- 布の距離拘束の原典は Macklin、Müller、Chentanez の [XPBD 論文（2016）](https://mmacklin.com/xpbd.pdf)。[CPU](../../../../../tools/ScarletRenderer/avatar/character_physics.js) と [WebGL](../../../../../tools/ScarletRenderer/avatar/gpu_wind.js) に実装。親 Git `6ba1086`、`6fe75ff`。
- [眼の断面図（@opg_092）](https://x.com/opg_092/status/2134201242331320758)を参考に白目、虹彩、影、反射を分離した。[r528 の制作記録](reviews/r528/Review.md) ／ [視線の実装](../../../../../tools/ScarletRenderer/avatar/gaze.js)。
- [補正シェイプの解説と手の資料](../../../../../tools/ScarletRenderer/avatar/README.md#曲げ角に応じた補正)には Maya、Unreal Engine の姿勢連動の例や、[MediBang の解説](https://medibangpaint.com/use/2021/03/how-to-draw-a-hand-intermediate/)を記載。実装は [関節補正](../../../../../tools/ScarletRenderer/avatar/flexion.py) と [手のひらの造形](../../../../../tools/ScarletRenderer/avatar/palm.py)。

## 人物造形の診断手法

- [Mankyu さん（@manaimovie）の音声付き制作解説](https://x.com/manaimovie/status/2132791365281120381)を参照。全身正面の物差し、顔と全身の各24コマ、顎へ向かう断面の中点、一房ずつ芯と断面を見せる順序を[計測と検算の手順](../../../../../tools/ScarletRenderer/avatar/TURNTABLE_STUDY.md)に取り込んだ。[4人の計測表](reviews/turntable_v01/Study.html)は当プロジェクトの全身回転映像と r691 から作成。候補の選定、検算用の視点分割、花飾りの位置推定は独自実装。投稿者の映像やコードは収録していない。

- [CheshireMew / character-3d 版 813a807](https://github.com/CheshireMew/character-3d/tree/813a80704e53eeee357b958430b74af26f24ea2d)（[MPL-2.0](https://github.com/CheshireMew/character-3d/blob/813a80704e53eeee357b958430b74af26f24ea2d/LICENSE)）。設定画の基準点、毛束の隙間、ひだの断面、画面の一点から重なりを調べる考え方を[採用理由と試作項目](../../../../../.agents/skills/scarletechoes-character-review/references/methods.md)に整理した。外部コード・素材の取り込みはない。独自に作成した[画素照会](../../../../../.agents/skills/scarletechoes-character-review/references/visibility.md)を、造形済みの r664 と [r662 の近景](reviews/r662/Portrait.png)で検証し、三つ編みや巻き髪と衣装の前後関係を確認した。

**追記用の項目**　原典の URL・版 ／ 参考にした手法と採用状況 ／ 取り込んだコード・素材 ／ 著者・利用条件 ／ 実装ファイル・導入版 ／ 検証記録。
