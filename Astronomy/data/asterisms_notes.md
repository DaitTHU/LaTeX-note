# 三垣二十八宿、星官与亮星表的来源和核查

[星官表](../chapters/asterisms.tex)与[亮星表](../chapters/bright_names.tex)采用现代整理本的星名对应关系。
传统的“星官”按成员编组，按该版本编定的星名并不说明历代观察者都这样称呼这颗星。
表中的星位、图上的时圈和各宿的角宽均以 J2000.0 为准。核查到下列机器可读版本，未重校《仪象考成》原刻及伊世同、潘鼐的纸本。

## 版本、出处与使用条件

- Karrie Berglund、Sun Shuwei 及 Stellarium 贡献者，[Chinese，25.4](https://github.com/Stellarium/stellarium/tree/v25.4/skycultures/chinese)，提交 `e12516c74886c7c7c46260eebba4ef34bf4cb05f`。[说明](https://github.com/Stellarium/stellarium/blob/v25.4/skycultures/chinese/description.md)的 “The List of The Twenty-Eight Mansions (J2000)”、“The list of Xingguans” 和 “Deep Space Objects” 三表与表注，配合 [index.json](https://github.com/Stellarium/stellarium/blob/v25.4/skycultures/chinese/index.json) 的 `constellations`、`common_names`、`lunar_system`。原编者以伊世同《中西对照恒星图表 1950.0》（1981）、《仪象考成》等为基础，另据潘鼐《中国恒星观测史》（2009）补录部分星名。
- David Nash（Astronomy Nexus），[HYG Stellar Database 4.1](https://github.com/astronexus/HYG-Database/tree/c7f7f883fe678cc7680169a50ccd7dcc49b060ce/hyg)，取 `hip`、`hr`、`con`、`bayer`、`flam`、`proper`，对本卷《亮星星表》摘录未收的恒星取 `ra`（时）、`dec`（度）、`mag`。这些是 J2000.0 赤道位置和星表中的视星等。西方专名依该版清单，不表示所有名称都经 IAU 核定，空栏也不排除另有名称。
- 上述两套数据的许可分别见 [Stellarium](https://github.com/Stellarium/stellarium/blob/v25.4/skycultures/chinese/description.md#license) 和 [HYG](https://github.com/astronexus/HYG-Database/blob/c7f7f883fe678cc7680169a50ccd7dcc49b060ce/hyg/CURRENT/LICENSE)。本卷选取其中的条目，统一星号写法，合并星名、星座和星位，分组排序，截取连线并重投影。下述 CSV、图、表中据这两套数据改编的部分按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 共享。此说明限于相应数据和图层。
- Hoffleit 与 Warren，[Bright Star Catalogue，第五修订版 V/50](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=V/50)，沿用本卷 [bright_stars.csv](bright_stars.csv)，另取同一转录本 [bsc5-all.json](https://github.com/brettonw/YaleBrightStarCatalog/tree/abffb3b7223ae37e879b0a3ff5b49ad06aed5576) 的 `SpType`。电子转录本 © 2016 Bretton Wade，附[该项目 MIT 许可原文](asterism_bsc_LICENSE.txt)。保留光谱型的前后缀、区间、冒号和复合型。星表数值为发表值，未自行推断观测日期或误差。
- 分图编号、三个星团的位置与[星图集](atlas_notes.md)共用，取 [messier.csv](messier.csv) 的 M7、M44 和 [atlas_cluster.csv](atlas_cluster.csv) 的 NGC 6231，后者据 [SIMBAD](https://simbad.harvard.edu/simbad/sim-id?Ident=NGC+6231)。

## 提取和核查记录

[asterisms.py](../analysis/asterisms.py) 从以下四个原件提取三份 UTF-8 CSV。原版按原行、字段核对，含表头的脚本输入列名见该脚本中的 `BRIGHT`、`GROUPS` 和 `MEMBERS`。本节行数不计表头。

| 文件 | 行数 | 提取与空栏 |
|---|---:|---|
| [asterism_groups.csv](asterism_groups.csv) | 318 | 按说明表排序，保留星区、星官、正星数、增星数和原表的星号标记。按名称、所属星区和附属关系配对 JSON 的三位星官编号，逐条保留折线，分号分开各段，空格分开节点。只有主星官有距星的 HIP 号。 |
| [asterism_members.csv](asterism_members.csv) | 1406 | 全体折线节点去重。除下文列出的 Gaia DR3 与三个 NGC 编号外，首列为 HIP。共 1399 个节点由 HYG 直接匹配，1297 个复用卷内 HR 星位和 V 星等，其余 102 个用 HYG 的原值。HR 已在卷内时不重复存星位和星等，星名与星号已在下表时也不复录，读取时按 HR 连接。 |
| [asterism_bright.csv](asterism_bright.csv) | 120 | 《亮星星表》中 V ≤ 2.4 的全部 83 条、补入的 25 颗距星、正文及寻星图另用的 12 颗星。末组 HR 号见脚本 `EXTRA`。按 HR 连接光谱型，以 HYG 的 HIP 号匹配首个中文名，所列 103 个西方专名用原表 `proper`。列名 `bayer` 优先取 Bayer 编号，余用 Flamsteed 编号或变星名。 |

### 星官、连线和辨认星

- 说明表 283 条传统星官、12 个括注“附”的小组、23 条近南极星官全收。原表用星号和斜线标出的天稷、天庙、东瓯、军门、轸宿土司空、器府保留名称，星数和缺失的辨认资料在排印时显示横线。它们已计入 283。附属星官不并入主星官重复计数。奎宿土司空与轸宿土司空依说明表及节点区分，编号 260 连到鲸鱼座 β 星（HIP 3419，HR 188），264 的原 JSON 虽写有“奎宿”但无节点，与本表的空行相配。
- 图形折线和星名分开核对。毕宿线延至附耳、井宿线延至钺、轸宿线还接到长沙和左右辖，这些线段不计入同名主星官。十二国按其所收的周、秦、赵、代等分组处理。核定后所有 1406 个节点各归入一行。星座栏只列这批节点所涉星座，不能从画出的点数倒推正星数。与说明表的正星数相比，25 行节点较少，宦者和海山两行较多，保留说明表的正、增两列。原星名记录的问号和星号保存在 CSV 中。被选作辨认星的九坎二、天庾三带星号，两条均标明参考文献 2。室、壁两宿的“𫓧”在排印时用“鈇”。
- HYG 以 HIP 为键时未匹配的 [三台六，HIP 55203](https://simbad.cds.unistra.fr/simbad/sim-id?Ident=%2A+ksi+UMa)、[西咸一，HIP 78727](https://simbad.cds.unistra.fr/simbad/sim-id?Ident=%2A+ksi+Sco)、[羽林军卅六，HIP 115125](https://simbad.u-strasbg.fr/simbad/sim-id?Ident=%2A+94+Aqr+B)，以及原数据直接用 [Gaia DR3 5350358584482202880 标识的海山二](https://simbad.cfa.harvard.edu/simbad/sim-id?Ident=Eta+Carinae)，只保留标识符、中文名和星座，分别属 UMa、Sco、Aqr、Car。四者不参加亮度排序。三个星团用各自的 NGC 编号识别。
- 辨认星选有位置和视星等的折线成员中星等数值最小的一条，等亮时按标识符字符串排序。分图由位置按 [star_fields.py](../analysis/star_fields.py) 的 `plate` 求得。幸臣（HIP 58519，HYG 6.94 等）暗于六等，图号只指天区。中名与星官、分图间设交叉链接。星官表按原分组标出星区，组内由相邻两条星官标签所在页判断是否补印续标。两颗“增”星弧矢增廿二、天津增廿九不在原正星连线内，按中名回指弧矢和天津。
- 三垣与二十八宿总图以北天极为中心作方位等距投影，每 20° 极距为图源 1 cm，赤经从正上方顺时针量。六道垣墙和二十八宿主星官所涉节点共 204 个，外圈为赤纬 −50°。淡色背景取 V ≤ 4 的星，留 0.1° 裁切余量，略去 T CrB。小尺度上的近邻星点可重合，金圈只标距星。

### 距星和亮星

- 采用 `lunar_system.defining_stars` 按角至轸的 28 个 HIP 号，与 `common_names` 的各宿一及主星官连线逐一核对。原文件的系统注记仍要求核实，故这里只把这组星作为明确选定的现代示例。说明表将斗宿距星记成 μ Sgr，但同列赤经 18 h 45 m 39.4 s 与 HIP 92041、HR 7039（φ Sgr）相符，取后者。箕宿一在 HYG 中记为 γ² Sgr。逐项比较说明表所列 J2000 赤经与本卷 V/50，氐宿一的秒数从 52.8 取 52.7，奎宿一从 12.3 取 12.4，翼宿一从 45.9 取 46.5，其余 25 项相同。
- 宿度按相邻距星赤经差向东取模，用现代一周 360° 的角度。说明表另一行按一周 365.25 度，本卷不抄用。相邻时差独立核对，室宿从 23 h 04 m 45.7 s 越零点至 00 h 13 m 14.2 s，觜宿为 337.2 恒星秒，井宿为 7718.1 恒星秒。星图外环各宿的起点与相应距星共用赤经，顺时针延伸至下一宿距星的时圈。四象的外弧各合并连续七宿，取实际的首尾时圈。全部弧段在排印前用未圆整赤经计算，所有角宽之和为 360°。觜、鬼两宿弧长较短，名称引到弧外。表列时、分、秒和度、角分在最后一步四舍五入，宿度保留两位小数。
- 逐一比对卷内 5095 条 HR 的星位和星等与 `bsc5-all.json` 的 RA、Dec、Vmag，原字符串相符。HR 1497 对应 HIP 21881，金牛座 τ 星、诸王六，另可核[《中西对照恒星录》印刷第 99 页](https://upload.wikimedia.org/wikipedia/commons/c/cb/NLC416-08jh009097-26009_%E4%B8%AD%E8%A5%BF%E5%B0%8D%E7%85%A7%E6%81%86%E6%98%9F%E9%8C%84.pdf#page=100)的 94 τ Tauri 行。HR 1910 为天关，HR 5993、5997 为钩钤一、二。十字架二（HR 4730、4731）和南门二（HR 5459、5460）按分量列光谱型和星等，沿用主分量的传统星名。HR 4731 的 α² Cru 取 V/50 的 Name，HR 5958 的 T CrB 取 VarID。[T CrB 的 1946 年爆发](https://doi.org/10.3847/1538-4357/adbe63)可达约二等，保留星表条目，在常态星图中略去。

## 从上游复核

日常离线构建用 `make ast`。只复核当前三个 CSV 生成的图表和测试可用 `make ast-check`，这两项均不下载或重新提取上游原件。

在仓库根目录可用以下命令做单独的上游复核。将四个原件和重建的 CSV 放入新目录，保持仓库中的摘录不动。脚本先核对四个文件的 SHA-256，再提取并匹配。已按固定提交运行并逐字节比对三份摘录。

```sh
source_dir=$(mktemp -d)
mkdir "$source_dir/check"
sky=https://raw.githubusercontent.com/Stellarium/stellarium/e12516c74886c7c7c46260eebba4ef34bf4cb05f/skycultures/chinese
curl -fLsS "$sky/index.json" -o "$source_dir/index.json"
curl -fLsS "$sky/description.md" -o "$source_dir/desc.md"
curl -fLsS https://raw.githubusercontent.com/astronexus/HYG-Database/c7f7f883fe678cc7680169a50ccd7dcc49b060ce/hyg/CURRENT/hygdata_v41.csv -o "$source_dir/hyg.csv"
curl -fLsS https://raw.githubusercontent.com/brettonw/YaleBrightStarCatalog/abffb3b7223ae37e879b0a3ff5b49ad06aed5576/bsc5-all.json -o "$source_dir/all.json"
python3 -B Astronomy/analysis/asterisms.py --extract "$source_dir" --dest "$source_dir/check"
for f in "$source_dir/check"/*.csv; do
    cmp "$f" "Astronomy/data/${f##*/}"
done
```
