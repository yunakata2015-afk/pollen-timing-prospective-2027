# 凍結データ スナップショット — MANIFEST（準備作業）

作成：2026-11-23（12月凍結の前倒し準備。本人指示 2026-11-23 18:34）

**これは凍結コミットではない。** 本ディレクトリは、2026-11-23 の全数再検証で検証済みとなった元データの
コピー／抽出を集めた「凍結準備スナップショット」である。正式な凍結は12月の凍結手続き
（プロトコル §11 の凍結宣言、GitHub への凍結コミット、Release v1.0-frozen、Zenodo DOI、OSF 事前登録）
をもって成立する。本スナップショット自体は GitHub に push していない。

- コピー元はすべて読み取り専用で扱い、原データ・既存ファイルは一切変更していない（コピーは `cp -p`）。
- 検証の根拠：`hidden_files/full-reverification-2026-11-23.md` および追補 `...-part3c.md`
  （花粉日次・ラベル・気象・訓練表は全数照合で不一致ゼロ、較正マップと headline Brier は完全再現済み）。
- 大津アンカー θ（開始 219.2／本格 323.0）は花子系統の量であり、その系統を明記した上で使用することが
  2026-11-23 に本人決定済み（ダーラム系統への定義し直しはしない）。

## 構成

| サブディレクトリ | 内容 | コピー元 |
|---|---|---|
| pollen-daily/ | 花子さん日次系列（79ファイル、2006–2021・地域別）＋ダーラム法日次（2024–2026） | hanako-clean-2026-11-11/out/ |
| labels/ | 開始日・本格開始日ラベル（花子さん／ダーラム全国／滋賀医大大津）、大津校正値、気候区分ラベル | hanako-clean-2026-11-11/final/ |
| weather/ | 気象庁日次（raw／積算気温付き）、県代表地点 xlsx、地点定義 stations.json | weather-2026-11-11/ |
| weather/per-prefecture/ | 県別 raw CSV（39県） | weather-2026-11-11/raw_*.csv |
| training-table/ | 再構築訓練表 part3-train-rebuild.csv（1,561行。poolrun 内部訓練表と全セル一致を part3c で確認済み） | full-reverification-2026-11-23-work/ |
| calibration/ | 凍結較正マップ calibration_maps.json（8マップ） | pool-run-2026-11-11/ |
| poolrun-inputs/ | 凍結コード poolrun.py が読み込む入力 pkl（sites_labeled / hanako_onset / coverage / moe_onset / moe_labeled） | hanako-clean-2026-11-11/ |
| shigamed-otsu/ | 滋賀医大大津ダーラム日次 2006–2021（CSV・xlsx） | shigamed-scrape-2026-11-11/ |
| derived-parameters/ | ドライランで poolrun.py の fit() から抽出した凍結パラメータ（地点中心・偏差プール等） | freeze-prep-2026-11-23/dry-run/params/ のコピー |

## MD5 一覧

| MD5 | ファイル |
|---|---|

| eb0176811b18a970109fc37be6fcefd3 | calibration/calibration_maps.json |
| db6b7908ccd18772b508632c4a3e9304 | derived-parameters/block_centers.csv |
| 92e5aabd5879e9c516de79b85b76df01 | derived-parameters/fit_meta.json |
| 5c39deca09d5625352fc1febcf5a4933 | derived-parameters/otsu_center_check.csv |
| dc7450f5ca46331c8ee25c3c0859c8b1 | derived-parameters/pools_deviations_long.csv |
| 9ef216c0bbc7b47404eae77a9aaed7b0 | derived-parameters/pools_meta.json |
| 93cb0978b4059a4da018146fc7d3f622 | derived-parameters/pref_centers.csv |
| ad28f9b90b56b015e145dfdeca23122e | derived-parameters/site_centers.csv |
| a4c2d6ca6b7d435f41a0bc6d859926b6 | derived-parameters/target_pairing.csv |
| 350258d505bf0f9f7e1dfeafc5997eb7 | labels/ダーラム法全国_開始日・本格開始日_2024-2026.xlsx |
| bdebb998a1e6e65c929eb61541ae75e6 | labels/大津_校正値_ダーラム法と空中花粉.xlsx |
| 0a21a06890769cd7f3d5206259438d7f | labels/気候区分ラベル.xlsx |
| 18408a1722642a13181d9781e5019ff5 | labels/滋賀医大_大津_開始日・本格開始日.xlsx |
| 97d6f2630beea2841e8c2f5b5d8d2cb9 | labels/花子さん_開始日・本格開始日_2006-2021.xlsx |
| c1b7c8484ecbd7e226f26bdaeb693907 | pollen-daily/ダーラム法_2024_日次.xlsx |
| 59fbef8fbe9cb035491250856b0c14f1 | pollen-daily/ダーラム法_2025_日次.xlsx |
| 3dcef5eb46de03739bbf6904ef38b978 | pollen-daily/ダーラム法_2026_日次.xlsx |
| 87e24aec5a345eea7b4cfbf521d16ac3 | pollen-daily/花子さん_2006_中四国_日次.xlsx |
| 99e8b195e92ab88c2b1c7d89372203e2 | pollen-daily/花子さん_2006_中部_日次.xlsx |
| 8a15cd38de344461735bfec0215fe67f | pollen-daily/花子さん_2006_関東_日次.xlsx |
| 3967f59279c7b3c6c5db337c1808a9c4 | pollen-daily/花子さん_2006_関西_日次.xlsx |
| bf3f3866e4f5431ad1e1f0bb93687806 | pollen-daily/花子さん_2007_中四国_日次.xlsx |
| c5faa0bcf171a9ec75828ed4d78522e3 | pollen-daily/花子さん_2007_中部_日次.xlsx |
| eb4671ded4cb4c55d4d54318c74c9616 | pollen-daily/花子さん_2007_九州_日次.xlsx |
| 00284cd99cf0d2f5dc29dcb6beebb37d | pollen-daily/花子さん_2007_関東_日次.xlsx |
| 571e62910791645462305af76f39fd7b | pollen-daily/花子さん_2007_関西_日次.xlsx |
| 416c8ec0a9fa1e749c301ddd7f11a520 | pollen-daily/花子さん_2008_中四国_日次.xlsx |
| 968f5165fbb7ad84c5b07a0f1486084f | pollen-daily/花子さん_2008_中部_日次.xlsx |
| 82f62cf6dc7dfb2f3199fc8112803ec8 | pollen-daily/花子さん_2008_九州_日次.xlsx |
| c762b359e3303306cb2baf413e5b79fd | pollen-daily/花子さん_2008_関東_日次.xlsx |
| 94a4c5243dd4cd1c7cda470192bffc65 | pollen-daily/花子さん_2008_関西_日次.xlsx |
| b7e6b7cd10811b2ce9d80e38a9adc353 | pollen-daily/花子さん_2009_中四国_日次.xlsx |
| fe0a7ee20c2d0b98589e1a6ce4fcffcd | pollen-daily/花子さん_2009_中部_日次.xlsx |
| 0fb84df8b81be48abfa9d24cf6947c64 | pollen-daily/花子さん_2009_九州_日次.xlsx |
| 0cce80f5c1cf2eb8d51cf5ce8af47efb | pollen-daily/花子さん_2009_関東_日次.xlsx |
| 6735a3683b195b3d27b98337f9d9c5a4 | pollen-daily/花子さん_2009_関西_日次.xlsx |
| 0c1c3d290d2cd970a7741e6e2fc6a72e | pollen-daily/花子さん_2010_中四国_日次.xlsx |
| 3f8f0ede5a4c66cb792e2934d4977a48 | pollen-daily/花子さん_2010_中部_日次.xlsx |
| e406994dce25f4fb93d6d1d58b118b1c | pollen-daily/花子さん_2010_九州_日次.xlsx |
| ad1f4a39b80fd1175dd880b9845fcd4b | pollen-daily/花子さん_2010_関東_日次.xlsx |
| 2da6b1f212cd783c3646c48c997a1220 | pollen-daily/花子さん_2010_関西_日次.xlsx |
| ccc7cefe376a60978742113de128dd5b | pollen-daily/花子さん_2011_中四国_日次.xlsx |
| cf1a3495d265f477ea682a98e6dc97ab | pollen-daily/花子さん_2011_中部_日次.xlsx |
| 0cf003db0b8282bd35e48ef45dda3ba1 | pollen-daily/花子さん_2011_九州_日次.xlsx |
| a69ef2a9fe3772aa2ee36ea8723b3a8c | pollen-daily/花子さん_2011_関東_日次.xlsx |
| c724ef8583b79dbc8d989a07f1f8674f | pollen-daily/花子さん_2011_関西_日次.xlsx |
| adb9158b5a1da2ec6e46a4a03b437bf9 | pollen-daily/花子さん_2012_中四国_日次.xlsx |
| 99e028a49926e16b25d1591a53d401a8 | pollen-daily/花子さん_2012_中部_日次.xlsx |
| de276157160bebad3c6a9181790db276 | pollen-daily/花子さん_2012_九州_日次.xlsx |
| cc888137baab47b6c5127da568d87483 | pollen-daily/花子さん_2012_関東_日次.xlsx |
| eb6bee5ff51082605693060ff4738661 | pollen-daily/花子さん_2012_関西_日次.xlsx |
| 766acb3a72887d7bb8d1ac118da38c3c | pollen-daily/花子さん_2013_中四国_日次.xlsx |
| 50a66673512b6b76904e0326ce9622d8 | pollen-daily/花子さん_2013_中部_日次.xlsx |
| 278567762272c0e79f59de755c82ddef | pollen-daily/花子さん_2013_九州_日次.xlsx |
| d80698562af216b17f4849aa0abb5a01 | pollen-daily/花子さん_2013_関東_日次.xlsx |
| 6b44e0f6b735f2ac525b06bafef919cc | pollen-daily/花子さん_2013_関西_日次.xlsx |
| 823eaaccd501bf637e30581c5f217345 | pollen-daily/花子さん_2014_中四国_日次.xlsx |
| b34633921529c7e49da00d628188b9f3 | pollen-daily/花子さん_2014_中部_日次.xlsx |
| 1d330fbcbc640f34aa53a1bce7210558 | pollen-daily/花子さん_2014_九州_日次.xlsx |
| 27b41364cf5ac7a3cd8956b51c873cd9 | pollen-daily/花子さん_2014_関東_日次.xlsx |
| b6d912a2a29f445fcce0912f762488fc | pollen-daily/花子さん_2014_関西_日次.xlsx |
| ccc5c4a3e4b15cde8b3d90a128dd5b6e | pollen-daily/花子さん_2015_中四国_日次.xlsx |
| 031bc39dd04215b5bb1ab3f4f460c892 | pollen-daily/花子さん_2015_中部_日次.xlsx |
| 7feef8abd6b031d32acea5a6a5db2528 | pollen-daily/花子さん_2015_九州_日次.xlsx |
| 6948978aa7eb63433e16e0606245e555 | pollen-daily/花子さん_2015_関東_日次.xlsx |
| e746741ab350756fccc513e9ea57b9be | pollen-daily/花子さん_2015_関西_日次.xlsx |
| 14fc8a8ca51390ea0884e2d9b13515bb | pollen-daily/花子さん_2016_中四国_日次.xlsx |
| 03775634577087f221e7605b065c8a94 | pollen-daily/花子さん_2016_中部_日次.xlsx |
| 39de3607ac1e567efc415514d16d7cc5 | pollen-daily/花子さん_2016_九州_日次.xlsx |
| d378c55924d2d51fdd9e74dc7c7e080a | pollen-daily/花子さん_2016_関東_日次.xlsx |
| aaf666872487d4b1eb2c52fa024915fc | pollen-daily/花子さん_2016_関西_日次.xlsx |
| c789e28d6b2f8b9880702e7af932abe8 | pollen-daily/花子さん_2017_中四国_日次.xlsx |
| b4cc5d03ea9ec97caa407803b585db88 | pollen-daily/花子さん_2017_中部_日次.xlsx |
| 4008243be7b8e0210c9515f6cb29df8a | pollen-daily/花子さん_2017_九州_日次.xlsx |
| d2804fdae677ff964600849344228f53 | pollen-daily/花子さん_2017_関東_日次.xlsx |
| 5e19561e9455ae0c733b2244cfae24e9 | pollen-daily/花子さん_2017_関西_日次.xlsx |
| 8fcbf5c936c8954ae18e78a2fc9f9318 | pollen-daily/花子さん_2018_中四国_日次.xlsx |
| 3d3970a40b504f16853fca6046b9c757 | pollen-daily/花子さん_2018_中部_日次.xlsx |
| 1ec1b381b14a421f50f45bf371f65977 | pollen-daily/花子さん_2018_九州_日次.xlsx |
| e1c84801c9285abdb9ccf99be8d2ff0c | pollen-daily/花子さん_2018_関東_日次.xlsx |
| 94c6ee97c4b08740543f521afdfbb8a8 | pollen-daily/花子さん_2018_関西_日次.xlsx |
| 88a94a3070e2554dc9c4e6e3f05b89ca | pollen-daily/花子さん_2019_中四国_日次.xlsx |
| cb34d6da13c3a4a3c68b61251757fa0f | pollen-daily/花子さん_2019_中部_日次.xlsx |
| 053c73cdb77dcd225b1d047fcb6e2196 | pollen-daily/花子さん_2019_九州_日次.xlsx |
| 9652f813c78b77da3160a5d57524c02a | pollen-daily/花子さん_2019_関東_日次.xlsx |
| d89ac7c8861adf5127ab077bdd4b4394 | pollen-daily/花子さん_2019_関西_日次.xlsx |
| 249d3585bce528653e12bc4bf738ad6f | pollen-daily/花子さん_2020_中四国_日次.xlsx |
| ba48249c17f54110e815473075cde01d | pollen-daily/花子さん_2020_中部_日次.xlsx |
| 7104e6252babfd7cf62b5f842ebbf1b0 | pollen-daily/花子さん_2020_九州_日次.xlsx |
| 327993767a25589490a5c4dd6801e7ea | pollen-daily/花子さん_2020_関東_日次.xlsx |
| 143b7c414a88a20334ff8e8277b5de03 | pollen-daily/花子さん_2020_関西_日次.xlsx |
| 20cac2f154e0e52e190d46c6b4dce1cf | pollen-daily/花子さん_2021_中四国_日次.xlsx |
| 7ace2418e16ce78e0dda9dae805a1f07 | pollen-daily/花子さん_2021_中部_日次.xlsx |
| 8eff7086733c5c379128768950478c08 | pollen-daily/花子さん_2021_九州_日次.xlsx |
| a102133b0629bac015b3c64733546f10 | pollen-daily/花子さん_2021_関東_日次.xlsx |
| 84d1ab8c2cc8303fa987cedd9ec17a7b | pollen-daily/花子さん_2021_関西_日次.xlsx |
| 84be8c0bdeff67dae3b5debcf1d5fe22 | poolrun-inputs/coverage.pkl |
| dac1a3c33891229e489b845c9c996a35 | poolrun-inputs/hanako_onset.pkl |
| 12c7a5b3de1b278edb9a2767b53baf4b | poolrun-inputs/moe_labeled.pkl |
| 814b28ecc2918813f04f2fcabd12569b | poolrun-inputs/moe_onset.pkl |
| 2df0edd04bf1b360337715c76332ee68 | poolrun-inputs/sites_labeled.pkl |
| 8a0d1ed9aa8160f1c9de915a370afd0a | shigamed-otsu/otsu_durham_daily_2006-2021.csv |
| ff22885e58b78bf0e2b100cd506208b6 | shigamed-otsu/滋賀医大_大津ダーラム日次_2006-2021.xlsx |
| 8d086c36eafe77b2091583dbb783c2bf | training-table/part3-train-rebuild.csv |
| a3932a757cd51e29061d1abf0327bd09 | weather/jma_daily_raw.csv |
| 10544e5261fdbdafab15832d80e244c3 | weather/jma_daily_with_cumtemp.csv |
| 6a9f5909c1b14b5c946dbe057bfb824b | weather/per-prefecture/raw_三重県.csv |
| e7f75e5c07251ec279794f1de2c2e887 | weather/per-prefecture/raw_京都府.csv |
| 89c744711f56614d381e11c8303dc018 | weather/per-prefecture/raw_佐賀県.csv |
| 0eeecd26f4d17102a6ab0149ab6b0b66 | weather/per-prefecture/raw_兵庫県.csv |
| c1aed650b0dc22e0cbfe04274a6ddf7c | weather/per-prefecture/raw_千葉県.csv |
| ff26002d818fc038861c31d2ff2a4679 | weather/per-prefecture/raw_和歌山県.csv |
| b1ca032e23f7be888db9a775e6260ea2 | weather/per-prefecture/raw_埼玉県.csv |
| 428c1b81771fa57f614c2ae414ced946 | weather/per-prefecture/raw_大分県.csv |
| 46853e99b4ccf81714d112fcab2e5f56 | weather/per-prefecture/raw_大阪府.csv |
| 6d9bc95395abe1d498ad164eb5d91de9 | weather/per-prefecture/raw_奈良県.csv |
| 0bbda980b8e218d275e0b6d428817fce | weather/per-prefecture/raw_宮崎県.csv |
| 3c6b3efbe913e8abb7f2bd6846572f94 | weather/per-prefecture/raw_富山県.csv |
| 0e02b3a1b6f52f750da3cd023243a8c0 | weather/per-prefecture/raw_山口県.csv |
| b6733bfe2b1e44eca2a343c24fa9326a | weather/per-prefecture/raw_山梨県.csv |
| 7ecf64a841230ac11c27b70e1004e055 | weather/per-prefecture/raw_岐阜県.csv |
| ac85cfd3635c092bf8824ba09a32b047 | weather/per-prefecture/raw_岡山県.csv |
| e9ddac9f2cb6de7918f535c032d690a1 | weather/per-prefecture/raw_島根県.csv |
| 9340aad822fc99f4e1c1826c4e5e11f1 | weather/per-prefecture/raw_広島県.csv |
| f5ff4f96cb664651257f29a0d6f88713 | weather/per-prefecture/raw_徳島県.csv |
| 2c54dbb5e6a0b3ba54070090be71faff | weather/per-prefecture/raw_愛媛県.csv |
| 40219aebfa73c27b21d0bb587dd24f26 | weather/per-prefecture/raw_愛知県.csv |
| c4b9fa9f1f60f441a82c26d8cf462969 | weather/per-prefecture/raw_新潟県.csv |
| ba94e24cd72aa106b9fc25f3409f1b44 | weather/per-prefecture/raw_東京都.csv |
| 411e3b163e8908bc9b8b2f889107c391 | weather/per-prefecture/raw_栃木県.csv |
| 1b3af5a5255dba65eef8e5058c30a756 | weather/per-prefecture/raw_滋賀県.csv |
| 41e8752364acd84a7e6b4de0ba4c12fc | weather/per-prefecture/raw_熊本県.csv |
| 358aebe7501b45b97785b1bae3fed8e9 | weather/per-prefecture/raw_石川県.csv |
| ccdc7857097fcd0efc77acadd9e83f2b | weather/per-prefecture/raw_神奈川県.csv |
| b4eb4fe8402571e4e12911967a6683c7 | weather/per-prefecture/raw_福井県.csv |
| 9bebdec3b4ea21e3da6c3372c79a0765 | weather/per-prefecture/raw_福岡県.csv |
| 071abf881357f6549491d4ba9982a09c | weather/per-prefecture/raw_群馬県.csv |
| 3a9af96e3c9d2a758fcc8c06ac496456 | weather/per-prefecture/raw_茨城県.csv |
| f328b1de60212e22afe24b18ae1fd562 | weather/per-prefecture/raw_長崎県.csv |
| c98fd31f25ddb2894701dc6d6e48a83e | weather/per-prefecture/raw_長野県.csv |
| 4eb85e50f0152803bf258f16dbc8c4ce | weather/per-prefecture/raw_静岡県.csv |
| b11cd0a04a55165b2c2ab91925d79ebb | weather/per-prefecture/raw_香川県.csv |
| fadebb29e61f1b5cc6ef5f100c9d6cb8 | weather/per-prefecture/raw_高知県.csv |
| a49476dded3ce93428246acd25f19ebb | weather/per-prefecture/raw_鳥取県.csv |
| 04a2937fa0d345c0fc6f1eeb6929880d | weather/per-prefecture/raw_鹿児島県.csv |
| ad491bf754beb8b40bf02168cf0b0670 | weather/stations.json |
| 4d74625dc193050404e1fe5144d2b0f0 | weather/気象データ_県代表地点_日次.xlsx |

ファイル数（MANIFEST.md 自体を除く）: 147
