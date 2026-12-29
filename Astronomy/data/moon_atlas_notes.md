# 月面图与太阳系天体参数的出处和核查记录

2026 年 12 月 29 日核对以下网页、表头和图注。
[复算程序](../analysis/moon_atlas.py)与[单元测试](../analysis/test_moon_atlas.py)只读本地表。
在仓库根目录运行 `make ast`，由同一份 [moon-atlas.tex](../generated/moon-atlas.tex) 提供正文示例、表格和两幅图的标注坐标。

## Clementine 月面图

NASA/JPL/USGS 于 1998 年 6 月 4 日发布的两幅 Clementine 镶嵌图均为正投影。
原图说明中约五万张照片是四幅正投影图合用的总数。
像元明暗表示 750 nm 的归一化反射亮度，不能由此直接读出高程。
两幅 JPEG 原样保存，均为 1719 × 1719 像素。
按 [NASA 媒体使用说明](https://www.nasa.gov/nasa-brand-center/images-and-media/)和 [JPL 图像使用说明](https://www.jpl.nasa.gov/jpl-image-use-policy/)作教育用途，图注保留 NASA/JPL/USGS 署名，地名、着陆点和标线另用 [TikZ](../figures/moon_atlas.tex) 绘制。

| 图心纬度、东经 | 来源和本地文件 | 原始 JPEG 的 SHA-256 |
| --- | --- | --- |
| 0°、0° | [PIA00302 正面](https://science.nasa.gov/photojournal/nearside-of-earths-moon-as-seen-by-the-clementine-spacecraft/) · [JPEG](../figures/observations/moon-PIA00302.jpg) | `c5bb394a48613440f24c59deb5e7cda253b14a18696e54f6f2cf4e37fbf92904` |
| 0°、180° | [PIA00304 背面](https://science.nasa.gov/photojournal/farside-view-of-earths-moon-as-seen-by-the-clementine-spacecraft/) · [JPEG](../figures/observations/moon-PIA00304.jpg) | `03b464a82d4ccaa75765cfee4f5a598e010de1ba436a7ec427f1001e6a266946` |

[月面地名表](moon_atlas_names.csv)取自 IAU 行星系统命名工作组（WGPSN）与 USGS 的[行星地名录](https://planetarynames.wr.usgs.gov/Page/MOON/target)的 [Stellarium 转录本](https://github.com/Stellarium/stellarium/blob/2496e93323564ac54f53a130061ed9e7cfd25662/data/nomenclature.fab)。
按 2026 年 12 月 11 日的提交固定版本，Git blob 为 `a3811e455ffa4f02c7e67ee86396f8eda0d71d61`。
按[地名录引注说明](https://planetarynames.wr.usgs.gov/Page/FAQ)与 [USGS 资料使用说明](https://www.usgs.gov/faqs/are-usgs-reportspublications-copyrighted)注明出处，只摘录地名、标识符、类别与数值，未采用词源注释、译文或软件代码。
下列脚本以小表的 ID 列为选样清单，在仓库根目录运行即可从[完整转录本](https://raw.githubusercontent.com/Stellarium/stellarium/2496e93323564ac54f53a130061ed9e7cfd25662/data/nomenclature.fab)重新抽取并逐项比对。

```python
import csv
from pathlib import Path
from urllib.request import urlopen

version = "2496e93323564ac54f53a130061ed9e7cfd25662"
url = f"https://raw.githubusercontent.com/Stellarium/stellarium/{version}/data/nomenclature.fab"
features = {}
with urlopen(url) as source:
    for line in source:
        if line.startswith(b"Moon\t"):
            fields = line.decode("utf-8").split("\t")
            features[fields[1]] = [fields[1], fields[2].split('"')[1], *fields[3:7]]
with Path("Astronomy/data/moon_atlas_names.csv").open(encoding="utf-8") as local:
    header, *rows = csv.reader(local)
assert [features[row[0]] for row in rows] == rows
```

38 处地形包括 26 个撞击坑（AA）、11 个月海（ME）及风暴洋（OC）。
原表中心纬度北正南负，经度向东从 0° 起算，直径单位为 km。
逐条按转录本原精度摘录，抽查 [IAU 第 326 号 Apollo](https://planetarynames.wr.usgs.gov/Feature/326) 的中心纬度 −35.69°、经度 −151.48° 和直径 524.23 km，与表中东经 208.522300° 等数值圆整后相符。
月海只标名称，撞击坑按球面小圆示意，角半径取直径除以月球平均直径，沿圆周等角取 60 点，各点分别作正投影。
所画圆不拟合实际坑缘，亦不作月面起伏或不同年代控制网的改正。
以左上角为原点向右、向下在原图估读，正面的 Plato、Tycho 和背面的 Tsiolkovskiy 中心约在 (770, 185)、(740, 1450)、(235, 1160) 像素处。
核对投影坐标时容许约 10 像素的目读误差，另将整圈反投影检验球面角半径。

## 月球着陆点

[着陆点表](moon_atlas_landings.csv)选录 Surveyor 1、六次 Apollo 载人登月、三次 Luna 采样返回和嫦娥三至六号，按着陆顺序排列。
年份按 [NASA 月球任务年表](https://science.nasa.gov/moon/missions/)核对，用着陆年，嫦娥四号发射于 2018 年，着陆于 2019 年。
坐标均来自着陆后 LROC 对月面实物的定位，采用月固坐标，无须按探测年份作岁差改正。
底图早于嫦娥任务，金点只表示坐标。

| 来源 | 选行和取值 |
| --- | --- |
| LROC2016 | [LROC Science Operations Team，Coordinates of Lunar Anthropogenic Targets，2016 年 7 月 28 日](https://lroc.im-ldi.com/data/support/downloads/2016_LROC_Coordinates_of_Human_Features.pdf)。ME（mean Earth/polar axis）系。逐行核对 Object、Mean Observed Lat、Mean Observed Lon、Uncertainty (m)。第 1 页取 Apollo 11、12、14、15、16、17 的 LM 行，排除仪器和月球车。第 2 页取 Surveyor 1、Luna 16、20、24、Chang'e 3，未取 Yutu Rover 或撞击点。嫦娥三号采用汇总表的 44.1214°、340.4883°，早期[图说](https://www.lroc.im-ldi.com/images/637)的经度为 340.4884°。 |
| [LROC1168](https://lroc.im-ldi.com/images/1168) | 嫦娥四号采用多次观测后的修订值 −45.4562°、177.5885°，95% 置信区间为 13 m。[早期地形图](https://lroc.im-ldi.com/images/1100)取 −45.4561°、177.5885°，纬度末位约合 3 m。 |
| [LROC1172](https://lroc.im-ldi.com/images/1172) | 嫦娥五号 43.0576°、308.0839°，约 20 m。 |
| [LROC1374](https://www.lroc.im-ldi.com/images/1374) | 嫦娥六号 −41.6385°、206.0148°，约 30 m。 |

不确定度列按各自来源的定义保留，未假定相同的统计意义或用作权重。
正文表内东经超过 180° 时减去 360°，经纬度显示至 0.01°。
图点、示例与弧长均从未圆整的经纬度求得，月球球形近似的半径取 [well_bodies.csv](well_bodies.csv) 中的 1737.4 km。
以半正矢公式独立核对嫦娥四号、六号着陆点间的球面角 20.84° 和弧长约 632 km。

## 八大行星

[行星补充表](moon_atlas_planets.csv)依 [JPL Planetary Physical Parameters](https://ssd.jpl.nasa.gov/planets/phys_par.html) 第一张表 Mercury 至 Neptune 八行录入。
分别核对 Equatorial Radius、Mean Radius（km）、Mass（10²⁴ kg）、Bulk Density（g/cm³）、Sidereal Rotation Period（日）与各列的参考文献代号、误差。
平均半径、质量及其误差已逐字核对 [well_bodies.csv](well_bodies.csv)，计算时依英文名连接，补充表只存这两列的来源代号。
原表星号表示由同表其他量推得，自转周期未列误差，空格保留。
金星和天王星的负号表示逆向自转。
逐星用等体积球的体积和质量核对平均密度，差异均小于表列不确定度。
土星的体积误差用 60268 km 和 58232 km 求得，取一位小数为 10.9%。

恒星公转周期（日）与轨道根数共用 [planetary_orbits.csv](planetary_orbits.csv)，原始 NASA 行星资料及核查见[逐表记录](audit.md)。
[JPL Approximate Positions of the Planets 表 1](https://ssd.jpl.nasa.gov/planets/approx_pos.html)给出 1800 至 2050 年的拟合参数，以 JDTDB 2451545.0 为起点，参考面与黄经起点为 J2000.0 平黄道和平春分点。
地球一项的公转轨道取地月质心。
半长轴用 au，偏心率无量纲，角用度。
以近日点黄经减升交点黄经得近日点幅角，平黄经减近日点黄经得平近点角，均取模 360°。
原表地月质心的倾角为 −0.00001531°，升交点列为 0°。
改写为正倾角时将交点和近日点幅角各移 180°，核对轨道面法向量、近日点黄经和平黄经不变。

## 主要天然卫星

[卫星表](moon_atlas_satellites.csv)按天体编号连接 [JPL Planetary Satellite Physical Parameters](https://ssd.jpl.nasa.gov/sats/phys_par/) 和 [JPL Planetary Satellite Mean Elements](https://ssd.jpl.nasa.gov/sats/elem/) 的主表，并核对主星和卫星名。
在八大行星的卫星中，选物理表有平均半径且至少 100 km 的 22 颗，另加 401、402、901，共 25 颗。
仅采用 JPL 和 NASA 的数值和标识符作教学比较，保留下列来源和误差。

- 物理表录 GM（km³/s²）、Mean Radius（km）、Mean Density（g/cm³）及每组的 sigma、ref。301、501、503、606 的 GM、半径及两列误差与 [well_bodies.csv](well_bodies.csv) 完全相同，在卫星表留空并按名称从该表读取。其余 `n/a` 沿用原意。海卫二（802）原表 GM 和 sigma 均写作 0.00000，密度缺测，未把零当作质量实测值，正文两项都用横线。
- 轨道表录星历代号、参考面、历元（TDB）、半长轴（km）、偏心率和恒星公转周期（日）。海卫二历元为 2020-01-01.0，其余为 2000-01-01.5。平均根数供比较，不作位置预报。参考面依 JPL 的 Laplace、equatorial 或 ecliptic 列保留。物理表的 GM 与轨道表可以来自不同版星历。
- 四颗 Galileo 卫星的公转周期与正文共用 [galilean.csv](galilean.csv)，来自 [NASA，2013 年 7 月《The Galilean Moons of Jupiter》第 2 页](https://www.nasa.gov/wp-content/uploads/2009/12/moons_of_jupiter_lithograph.pdf#page=2)。JPL 的 JUP365 表列木卫一、木卫二周期 1.762732、3.525463 日，与 NASA 的 1.769、3.551 日不一致。输入保留 JPL 原列，展示用 NASA 四行。此处半长轴沿用 JPL，正文平均距离见 NASA 原表。
- GM 除以 [common.G](../analysis/common.py) 得质量，先统一到 SI，再用 10²⁰ kg 为单位。质量通常保留至多四位有效数字，GM 相对不确定度超过 1% 或 10% 时分别降至至多三位或两位。海卫八的 GM 为 2.58342 ± 2.42070 km³/s²，只宜判断量级。
- 用 GM 和平均半径独立核对各颗卫星密度。冥卫一（901）在 JPL 表列 1.853 ± 0.004 g/cm³，与 [Brozović 和 Jacobson，2024，AJ 167，256，摘要](https://doi.org/10.3847/1538-3881/ad39f0)中的冥王星值一致。该文的冥卫一为 1.705 ± 0.006 g/cm³。保留网页原列，正文用 GM = 106.1 km³/s² 和 R = 606.0 km 复算，得 1.70531 g/cm³，显示 1.705。其余有数据的行均在表列不确定度内。
