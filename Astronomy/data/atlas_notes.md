# 全天星图与四季星空的来源和核查

[附录 A](../chapters/atlas_appendix.tex)的星位、星界、连线和读数由 [sky_atlas.py](../analysis/sky_atlas.py) 生成。
[star_fields.py](../analysis/star_fields.py) 提供分图号、星表、星团位置的读取和投影计算。
[图源](../figures/atlas_appendix.tex)只安排画幅、图例和标注样式。
所有图都由数值资料绘出，未使用星图截图。

## 新录各表

- [atlas_constellations.csv](atlas_constellations.csv) 的 88 行是星座名称对照。
  三字母缩写（区分大小写）及拉丁名据[国际天文学联合会](https://www.iau.org/IAU/Astronomy-FAQs/Constellations.aspx)，简体中文名参照香港太空馆[《西方星座中英对照表》](https://hk.space.museum/sc/web/spm/resources/teachers-corner/constellations-and-myths/glossary-of-western-constellations.html)。
  仅取通用名称和标识符，未复制原图或释文。
  用缩写连接下面两张表时改用大写，排印时仍用 IAU 写法。
- [atlas_boundaries.csv](atlas_boundaries.csv) 和 [atlas_centres.csv](atlas_centres.csv) 据 Pierre Barbier 的 [Constellation Boundaries](https://www.pbarbier.com/constellations/boundaries.html)（页面更新于 2022-04-07）。
  采用其按 E. Delporte（1930）整理的电子版，未重录原书。
  星界在 B1875.0 沿时圈和赤纬圈给定，Barbier 合并共线的公共边，插值后转到 J2000.0。
  取 [lines_in_20.txt](https://www.pbarbier.com/constellations/lines_in_20.txt) 的全部 7121 个点，保留行序、赤经（时）、赤纬（度）和两端点组成的线段号。
  只连同号的相邻点。597 段连续折线中的每条公共边只画一次。
  首行是 `0.1022250 -81.803966 559:560`，末行是 `7.2679819 -85.261446 621:620`。
  [centers_20.txt](https://www.pbarbier.com/constellations/centers_20.txt) 的 90 行另含面积（平方度）、面积排名和星座代号。名称位置以面积加权的坐标为起点，避开亮星及邻近标注。
  巨蛇座总行 SER 用来核对总面积，作图分别用蛇首 SER1、蛇尾 SER2。
  两表仅改变分隔符并加列名，图中进行了投影、裁切、着色及文字避让。按[作者的使用条款](https://www.pbarbier.com/terms.html)，这两表和据此改绘的图层以 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 共享。
- [atlas_cluster.csv](atlas_cluster.csv) 补录一个疏散星团的中心。取 CDS [SIMBAD 的 NGC 6231 条目](https://simbad.harvard.edu/simbad/sim-id?Ident=NGC+6231)，ICRS、历元 J2000，赤经 16 时 54 分 14.4 秒、赤纬 −41 度 48 分 53 秒。
  数据库的坐标出处为 Gaia Collaboration（2023），[A&A 674, A37，表 1](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/A%2BA/674/A37)。
  保留 SIMBAD 展示精度，不把星团中心当作恒星的精确星位。
- [atlas_guides.csv](atlas_guides.csv) 是本卷为认星编排的 58 条折线，按 HR 号依次连接。首列记所画星形，允许跨星座。
  例如御夫座五边形接金牛座的 HR 1791，飞马座大四边形接仙女座的 HR 15。
  表内没有古代星官的成员判定，也不规定现代星座的边界。

## 共用资料和图面约定

- 复用 [bright_stars.csv](bright_stars.csv) 的 Hoffleit 与 Warren《亮星星表》[V/50](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=V/50)，转录本及许可见[星名表的说明](asterisms_notes.md)。
  星位采用 J2000.0 赤道坐标。5095 条中有 15 条是为正文火星图补录的六等以暗的星。
  余下 5080 条中，HR 5958 即北冕座 T，目录所列 V = 2.00 与[爆发时的峰值](https://doi.org/10.3847/1538-4357/adbe63)相当，认星图略去这一条。
  全天分图和黄道带图采用其余 5079 条。HR 4730、4731 以及 HR 5459、5460 这两对近邻分量各保留两个星点，名称各标一次。
  亮度按星表值固定，图例以分图所用的点径为准。缩小的总图取 V ≤ 4.2，共 629 条。
- 星名及中西对照图的星官线段复用 [asterism_bright.csv](asterism_bright.csv)、[asterism_groups.csv](asterism_groups.csv)、[asterism_members.csv](asterism_members.csv)。
  编者为 Karrie Berglund、Sun Shuwei 及 Stellarium 贡献者（Chinese，25.4）和 David Nash（HYG v4.1），版本、链接和署名见[星名表的说明](asterisms_notes.md)。
  每组对照图中，上下两图的星位一一相同。截取所选星官中两端都能在六等星表内定位的线段，按需要改标常用名和西式星号。
  相关改编部分沿用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。
- 菱形按 [messier.csv](messier.csv) 的 16 个天体和 NGC 6231 的中心绘制。各只在所属主图标一次，M81、M82 很近。
  星表、火星星历和 Messier 表的获取方法见[数据说明](README.md)，星表中编号的对应关系见[核查记录](audit.md)。
- 分图索引按赤纬先分极区。赤纬不低于 +45° 的天区归 N，不高于 −45° 的归 S，两图的外圈分别画到 +38° 和 −38°。
  其余按赤经分 6 幅，从 0 时起每 4 时一幅，含左端值、不含右端值。
  各图用球极投影，矩形图心在该段正中的天赤道上，向东为左，向北为上。
  投影面上从图心到两组边的距离用图心处每度所占长度量，分别为 39 和 54。它们是平面长度，不能直接读成球面角距。
  黄道沿用第二章的 J2000.0 黄赤交角 23.4393°。银道大圆垂直于第五章采用的北银极方向（赤经 192.85948°、赤纬 27.12825°）。
  黄道带沿黄经每 90° 分行，两端各重叠 5°。对星界折线两端的黄纬作线性内插，求出黄道与星界的 13 个交点，仅用来安排星座缩写。
- 正文取景图按[第一章](../figures/sky.tex)和[第二章](../figures/models.tex)的黄经范围 65.8° 至 78° 和 63° 至 89°、共同的黄纬范围 −2° 至 4° 取框。
  边线分段后转入第三章猎户座球极投影的平面。用 [mars_track.csv](mars_track.csv) 的 27 组地心星位描线，其中 21 个整十日间隔的样本标点。
  北天星轨取曝光开始时的图框，按第一章的实际裁切范围绘出。
  第三章天极图的朝向对应曝光两恒星时后，画在起始时刻的底图上须顺时针旋转 30°。
- 四季图假定北纬 40°、东经 116.4°，以 2000 年各月 15 日北京时间 21 时（UTC 13 时）为例，采用[美国海军天文台的平恒星时近似式](https://aa.usno.navy.mil/faq/GAST)。
  UT1、TT 均用 UTC 近似，不计该年内的岁差、恒星自行及大气折射、消光。地平以上取 V ≤ 5。
  天顶居中，正北在上，正东在左，半径正比于天顶距。方位角从北向东量。方位、高度在排印前圆整至整度。

## 复查结果

- 按 88 个星座汇总面积为 41252.94 平方度。另用 [Roman（1987），VI/42](https://cdsarc.cds.unistra.fr/viz-bin/Cat?VI/42) 的[赤经区间与赤纬下限表](https://github.com/astropy/astropy/blob/main/astropy/coordinates/data/constellation_data_roman87.dat)交叉检查。
  先将图上文字中心反投影到天球，再按 IAU 1976 岁差近似回推 1.25 儒略世纪，按 B1875.0 区间查星座。
  检查了全部 89 个分区的原始标注参考点、八幅分图的 100 处缩写、两幅西式对照图及黄道带上的缩写、黄道所经 13 段的中点。
  天箭座中央较窄，避让曾使缩写落入狐狸座，改放在两端较宽的部分后复核均相符。
  这一步只用于检查标注位置，星界几何仍取 Barbier 的 J2000.0 折线。Roman 表不参与编译或日常测试。
- 按 HR 星位计算，第一章火星图的参照星 A（HR 1497）与毕宿五（HR 1457）相距 6.61709°。
  参照星的投影在第三章猎户座图的北边框外。四季图在 4、7、10、1 月的当地平恒星时依次约为 10 时 22 分、16 时 20 分、22 时 23 分、4 时 23 分。
- [离线测试](../analysis/test_sky_atlas.py)检查整度网格、四图交界处重叠、全部星表条目及深空天体的主图、星界折线步长、黄道与银道、北京的方位和恒星时、取景框的相对朝向和两组对照图的星点一致性。

## 从原表重新提取星界

将上面链接的 `lines_in_20.txt` 和 `centers_20.txt` 放入同一目录，例如 `/tmp/atlas-source`。
从仓库根目录运行以下命令，在临时目录重新转换并逐字节比对。此步骤与常规的 `make ast-check` 分开，不需要安装第三方库。

```sh
mkdir -p /tmp/atlas-check
PYTHONPATH=Astronomy/analysis python3 -B -c 'from pathlib import Path; from sky_atlas import import_boundaries; import_boundaries(Path("/tmp/atlas-source"), Path("/tmp/atlas-check"))'
cmp /tmp/atlas-check/atlas_boundaries.csv Astronomy/data/atlas_boundaries.csv
cmp /tmp/atlas-check/atlas_centres.csv Astronomy/data/atlas_centres.csv
python3 -B -m unittest discover -s Astronomy/analysis -p 'test_sky_atlas.py'
```
