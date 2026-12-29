# 天文学卷的数据与复算

本目录保存各章用到的观测摘录、发表的参数、模型网格和选样标记。
[分析程序](../analysis/)读取这些输入，向 [generated](../generated/) 写出数值宏、表格行、绘图坐标和图像。正文和图册都直接读取生成物。
读者编译讲义时无需科学计算环境或网络。观测照片另见[图像出处](../figures/observations/README.md)。

手录小表的原刊页码、选行、异文和核查边界见[逐表核查记录](audit.md)。

## 从仓库根目录运行

运行 `make ast` 依次复算、校验、测试并编译图册和正文。
只更新数据用 `make ast-data`，只核对和测试用 `make ast-check`。
没有 Make 时按顺序执行下列命令。

```sh
python3 Astronomy/analysis/build.py
python3 Astronomy/analysis/build.py --check
python3 -B -m unittest discover -s Astronomy/analysis
python3 scripts/build_notes.py AST
```

日常复算用 Python 3.9 或更高版本的标准库。程序先在临时目录运行全部常规计算，成功后只更新有变化的结果。
光阑衍射图由标准库生成。未安装 Pillow 时逐字节比较，压缩编码不同也会触发更新。
`--check` 只比较，缺失、过期或多余的生成物都会使检查失败。单元测试另用解析解、独立算式、积分步长减半等方法检验数值。
直接编译 TeX 不会刷新数据。

日月食地图另需 NumPy 和 contourpy，赫罗图密度层另需 NumPy、Pillow 和三份外部星表。
下文「教学模型与模拟图像」中的矢量图和位图用 `--views` 复算，需要 NumPy 和 Pillow，所需输入均在仓库内。
三个选项可以分别使用，也可以合并使用。将示例路径换成存放文件的本地目录，选用已装相应包的 Python。

```sh
make ast AST_FLAGS="--views"
make ast PYTHON=python3 AST_FLAGS="--maps --hr-dir /path/to/vizier"
make ast-check PYTHON=python3 AST_FLAGS="--maps --hr-dir /path/to/vizier"
```

没有指定相应选项时，程序按 [snapshots.json](snapshots.json) 核对生成物、生成程序及仓库内相关输入的 SHA-256，输出 `SHA-256 only`。此时未复算相应图层。
指定选项时重新计算。TeX 和矢量 PDF 逐字节比较，PNG 比较同尺寸同模式的像素，容许各通道因浮点舍入相差 1 级。图像相符时保留既有编码。
更换数据版本或算法后，先查阅差异和图面，再保留生成物及程序同步更新的摘要。不要手改摘要。

## 读数约定

- CSV 用 UTF-8、首行列名、小数点和逗号分隔。标识符保留为文本。空字段表示该字段缺测或没有给定，不能补零。同一天的多次测量分别保留。
- 时间、角度和距离按列名及下文约定。星等沿用原通带，log 为十进对数。物理常数见 [common.py](../analysis/common.py)。计算保留中间精度，仅在输出时圆整。按史料重演取整的例子单列说明。
- 注明图上估读或代表值的条目，其精度仅限原读数。更新数据后也要同步复查原文。文献的参数拟合与讲义的演算分开标明。sigma 列与对应量同单位，err_minus 和 err_plus 分别为向下和向上的误差幅度，corr_MH 为两距离比的相关系数。只代入中心值的例题也保留表列误差，未列误差不等于误差为零。
- 下表省略 CSV 扩展名。原始 ASCII、GeoJSON 和各目录中的出处声明随数据保留。第三方数据沿用各自发布者的使用与署名条件。

## 第一、二章　历法、天体位置和轨道

金星相位图、木卫视场图、轨道转移图和光阑衍射图采用教学模型。
[solar_system.py](../analysis/solar_system.py) 按圆轨道上四个位置求地心距离和亮面比例，B 取地球视线与轨道的切点。
木卫视场取共面、侧视圆轨道，按木卫一至四的顺序，初相位设为 225°、25°、195°、0°，以木卫一的半个周期为取样间隔。各位置为相对于木星中心的有向投影距离，以百万千米为单位。木星引力参数按各星平均距离的立方与周期平方之比计算，忽略卫星质量和摄动。
地球卫星例算沿用月球检验的球形地球近似，取半径 6371 km、表面重力加速度 9.8 m/s²，按 periods 的恒星年换算恒星日。低轨高度设为 400 km。
静止轨道图直接采用计算所得的轨道半径与地球半径之比，未用正文中取整的高度反算。从赤道面上方 7° 作正投影，卫星和星下点各向东转过 90°。
地火转移用 planetary_orbits 中地球和火星的半长轴和周期，把两轨道近似为共面圆轨道，取与两圆相切的椭圆周期的一半为飞行时间。图中火星出发位置与正文的领先角来自同一计算。载人飞船变轨图仅示意几何关系，未按实际任务比例绘制。
地球公转速率由公转周期和 [common.py](../analysis/common.py) 中的太阳引力参数求得。用日心转移轨道在近日点的速率减去地球公转速率，得到地心双曲余速。再用上述球形地球模型算出从 400 km 圆轨道出发的一次切向点火所需的速度增量。有效排气速率设为 3.2 km/s，用理想火箭方程估算质量比，初质量指这次点火前的质量。
例题图以点火处的地心距为单位，由地心双曲余速和近地点距离求偏心率和出射方向，取渐近线竖直向上，与日心转移图方向一致。地球半径缩小以显出轨道。
潮汐锁定图放大形变，以月心为原点画出一阶潮汐加速度。引力弹弓图用偏心率 1.72 的双曲线示意，将同一对渐近速度用于日心速度合成，未代入具体任务数据。
[optics.py](../analysis/optics.py) 对均匀照明的理想圆孔计算 Airy 光强，径向坐标以第一暗环半径为单位。双星剖面按两颗不相干的等亮点源的光强相加。
可变光阑用十二段等半径圆弧围成通光孔，口径为内切圆直径。图中的刃口曲率半径与全开时的内切圆半径之比为 1.55∶1.12。假定入瞳内等幅同相，忽略像差。星芒与孔形的关系见[光阑衍射研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC6240111/)。图中的叶片几何与视场均为教学设定。
三幅单色星像取通光孔二维 Fourier 变换的模平方，以各自的中央峰值归一化。利用中心对称性和散度定理，将面积分化为沿刃口的线积分。在每段圆弧上用 Fejér 第一求积公式，近景用 20 个节点，大视场用 64 个节点。图中第一暗环半径沿叶片中点的法线方向求得。测试另按极坐标直接对通光孔积分。
两幅近景以相对光强的立方根显示。大视场沿用收小后的同一通光孔，对相对光强取常用对数，低于色标下限和高于上限的值分别用色标两端的颜色表示。

| 文件 | 出处与处理 |
| --- | --- |
| galilean | [NASA，The Galilean Moons of Jupiter，2013 年 7 月，第 2 页](https://www.nasa.gov/wp-content/uploads/2009/12/moons_of_jupiter_lithograph.pdf#page=2)。四颗 Galileo 卫星相对木星的平均距离（km）和公转周期（地球日）。原表为科普汇编的标量平均值，未指定历元、时标、方向或误差。仅摘录数值，按 [NASA 教育用途说明](https://www.nasa.gov/nasa-brand-center/images-and-media/)注明出处。 |
| yuan | [《元史》卷五十二所录测影](../chapters/periods.tex)，至元十四年十一月三个日期，影长折尺。按每日百刻，先截取回推的整刻数再求中点。 |
| periods，almanac | [历法与食周期](../chapters/periods.tex)采用的平均月、年长度，单位为日。交点退行周期以儒略年计，见 [NASA 日食周期分析](https://eclipse.gsfc.nasa.gov/SEsaros/SEperiodicity.html)。[香港天文台年历 2025](https://www.hko.gov.hk/tc/gts/astron2025/files/HKO_almanac_2025.pdf)的北京时间，朔所在民用日为初一，大暑只用日期。 |
| lunar_parallax | 2011-06-15 [Cunow 两地月食照片](https://www.pretoria-astronomy.co.za/pdf/parallax.pdf)图 1–5 的作者报告值，单位为月面直径。城市坐标取近似值，东经、北纬为正。星下点和影径来自[本例所引的 IMCCE 与 NASA 资料](../chapters/measure.tex)，时刻从 UT 零时起算分钟。对经纬度分别作线性内插，再计算垂直于视线的基线。 |
| eclipse_elements_1973，eclipse_geometry_1973，eclipse_path_1973 | [NASA/GSFC，Fred Espenak](https://eclipse.gsfc.nasa.gov/SEbeselm/SEbeselm1951/SE1973Jun30Tbeselm.html) 1973-06-30 日食的 Bessel 根数。以 TD 小时差为自变量，系数从常数项起排列，距离以地球赤道半径为单位。用[路径表](https://eclipse.gsfc.nasa.gov/SEpath/SEpath1951/SE1973Jun30Tpath.html)五个 UT 时刻的中心、南北界和中心处的全食时长独立核对。昼夜按 11:30 UT 的影轴方向近似计算。逐点二分求本影到达和离开的时刻，每满 30 秒叠一层半透明阴影。 |
| concorde_1973 | 洛斯阿拉莫斯科学实验室的协和 001 号第 376 次飞行航迹图，载于 D. H. Liebenberg 的 [Intercepting the shadow，Mach 2，2018 年 6 月，第 5 页](https://mach-2-magazine.co.uk/wp-content/uploads/2018/06/Mach-2-magazine-Jun-2018.pdf#page=5)。沿图例中标作 “Actual path Flight 376” 的点线从拉斯帕尔马斯向拉密堡依次读出 28 个点。以原图 5° 经纬网的 45 个交点拟合像素坐标到经纬度的二元三次多项式，东经、北纬为正，读图估值取到 0.1°。各点时间间隔不等，原始机载定位记录未取得。原图的月影按 55,000 英尺高度绘制，讲义中的本影和全食带另按海平面计算。 |
| eclipse_geometry_2011 | P. Rocher，[IMCCE 2011-06-15 月食历表](https://www.imcce.fr/newsletter/docs/eclipselune_juin2011.pdf)第 1 页食甚时的地心赤道坐标及赤道地平视差。地影中心和月心赤经用时分秒，地影中心赤纬、月球视差用度分秒，太阳视差用角秒。与 lunar_parallax 中第 2 页的食甚时刻（UTC 20 时 12.6 分）、月球直射点及两站坐标联用。由地影中心的反方向求太阳方向，分别求日心和月心在地平线上的轨迹。只摘录数值，原表版权属 IMCCE。 |
| eclipse_moon_2024 | 旧图存档。[EclipseWise](https://www.eclipsewise.com/lunar/LEprime/2001-2100/LE2024Sep18Pprime.html) 2024-09-18 食甚时的月球星下点和地平视差，列名 west、south 表示向西、向南的正数。 |
| ne_110m_coastline.geojson | [Natural Earth v5.1.2](https://github.com/nvkelso/natural-earth-vector/tree/v5.1.2/geojson) 1:110m 海岸线，公有领域。日月食地图均用等距圆柱投影，东经、北纬为正，按 WGS 84、零海拔计算，忽略折射。 |
| bright_stars | Hoffleit 与 Warren，V/50，J2000.0。HR 编号、赤经时分秒、赤纬度分秒和 V 星等。保留 V ≤ 6，火星图内放宽到 6.5。北天星轨取 V ≤ 5.1，先按画框外接圆选星，再将四恒星时内的轨迹裁到画框内。初始方位从北天极星图顺时针转 30°，球极投影示例沿用这组星位。地景与卫星过境为示意。第二章[地轴与天轴](../figures/earth-axis.tex)的北天星图复用同一份 north.tex，取 V < 4.25 的星，星心离圆形图框边缘至少 2 pt，仅显示北纬 40° 地平以上的星空。星位及赤经网格取第一章四恒星时曝光的中间时刻，与第三章两幅北天极星图同向，正右方为赤经 12 时 36 分。第五章沿用同一份星表。 |
| mars_track，mars_quadrature | [JPL Horizons 地心星历](https://spider.seds.org/spider/Mars/Eph/me2022.txt)和[天象年表](https://spider.seds.org/spider/Mars/mars2022.html)。取地心 UT 零时的 ICRF/J2000.0 赤经、赤纬，按黄赤交角 23.4393° 转黄道坐标。2022-08-30 至 2023-03-18 每十天标一个点（mark=1），另六个零时用于描线和辨认转向（mark=0）。方照用四个 UT 零时的日距角分两段线性内插。 |
| tycho，synodic | [Kepler《新天文学》第 42 章](https://publikationen.badw.de/de/002334739/002334739.pdf#page=274)前两行。日期、午后时刻及太阳和火星的宫、度、分、秒沿用原表。[JPL 轨道要素](https://ssd.jpl.nasa.gov/planets/approx_pos.html)和 [NASA 行星资料](https://nssdc.gsfc.nasa.gov/planetary/factsheet/)的现代代表值。圆轨道近似另用 [NASA 收录的表 1-1](https://ntrs.nasa.gov/api/citations/19710004632/downloads/19710004632.pdf) 的会合周期和轨道尺度，金星半径由大距角另求。半长轴以 au 计，周期以日计，分析时再归一化。 |

### 太阳系轨道图与第三定律

[planetary_orbits.csv](planetary_orbits.csv) 采用 [JPL 近似轨道要素表 1](https://ssd.jpl.nasa.gov/planets/approx_pos.html)（1800 至 2050 年）和 [NASA 行星资料](https://nssdc.gsfc.nasa.gov/planetary/factsheet/)各星的恒星公转周期（日）。
六列依次为 J2000.0 的半长轴（au）、偏心率、轨道倾角、平黄经、近日点黄经和升交点黄经，角度用度，后六列为每儒略世纪变化率。
表 2.2 使用 J2000.0 的半长轴，地球一行用地月质心。水星进动例题共用此表的水星半长轴和偏心率。

[asteroids.csv](asteroids.csv) 摘自 NASA/JPL-Caltech [SBDB Query API 1.0](https://ssd-api.jpl.nasa.gov/doc/sbdb_query.html)，保留 [MBA 和 TJN 分类](https://ssd-api.jpl.nasa.gov/doc/sbdb_filter.html)、编号、密切轨道历元（JD TDB）、半长轴（au）、偏心率、倾角、升交点黄经、近日点幅角、平近点角（角度均为度）及绝对星等 H。
2026-12-29 取已编号天体，按 H 升序、同值按编号字段排序。将[主带前 1400 条](https://ssd-api.jpl.nasa.gov/sbdb_query.api?fields=pdes,class,epoch,a,e,i,om,w,ma,H&sb-class=MBA&sb-ns=n&sort=H,pdes&full-prec=true&limit=1400)和[木星特洛伊群前 400 条](https://ssd-api.jpl.nasa.gov/sbdb_query.api?fields=pdes,class,epoch,a,e,i,om,w,ma,H&sb-class=TJN&sb-ns=n&sort=H,pdes&full-prec=true&limit=400)分别保存为 MBA.json 和 TJN.json。
用 `python3 Astronomy/analysis/extract.py --asteroids /path/to/json` 从两份本地响应提取全部行。数据库持续更新，原图以随卷 CSV 为准。数据沿用 [JPL 接口使用条件](https://ssd-api.jpl.nasa.gov/doc/index.php)，接口响应未另列开放许可。

[planetary_orbits.py](../analysis/planetary_orbits.py) 在两类中统一取 H < 11.5，末行 H 分别为 11.54、11.71，均已越过截点。入图 1357、320 颗，未按方位筛选，点密度受选样和发现条件影响。
全部密切要素对应 JD 2461200.5（2026 年 6 月 9 日 0 时 TDB）。行星按相距 J2000.0 的儒略世纪数线性更新要素，以平黄经减近日点黄经得到平近点角。
对各天体解 Kepler 方程，将轨道面内坐标转到日心 J2000.0 平黄道与平春分点坐标系，取前两分量。图为几何位置，不作光行时改正。右图复用左图坐标，放大 16 倍。

### Halley 彗星和引力阱

[halley.csv](halley.csv) 取自 [NASA/JPL Horizons 1P/Halley 要素查询](https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=%2790000030%27&CENTER=%27500%4010%27&EPHEM_TYPE=ELEMENTS&REF_PLANE=ECLIPTIC&OUT_UNITS=AU-D&TLIST=2446470.5)，API 1.2，记录 90000030，解 JPL#75，日心 DE441，J2000.0 黄道坐标系。历元为 JD 2446470.5 TDB，半长轴用 au，偏心率无量纲，周期用日。
[planetary_orbits.py](../analysis/planetary_orbits.py) 固定这一天的密切椭圆，从近日点起将平近点角等分为 24 段，用 Newton 迭代解 Kepler 方程，再在轨道平面内作图。阴影取第一段及到达远日点前的最后一段，每年按 365.25 日换算。这里只比较两体模型中的运动快慢，不能用这些点预报下一次回归。

[well_bodies.csv](well_bodies.csv) 保存 [NASA/JPL 行星物理参数](https://ssd.jpl.nasa.gov/planets/phys_par.html)及[卫星物理参数](https://ssd.jpl.nasa.gov/sats/phys_par/)，2026-12-29 读取。平均半径单位为 km，行星用质量（10²⁴ kg），卫星用引力参数（km³/s²）。保留原表误差，空栏表示该表未取用的另一种质量参数。两组数据沿用 NASA/JPL 的发布条件，未另附开放许可证。
[solar_system.py](../analysis/solar_system.py) 只取中心值，行星质量用共用常数 G 转成引力参数。均按球对称天体处理，忽略自转、其他天体和大气，井深为 GM/(gR)，取 g = 9.8 m/s²。与本章地球卫星估算的区别在于此处地球也用表列质量、平均半径。图形以千公里为坐标单位，井深标签以公里为单位保留三位有效数字。
两版图共用 [天体图源](../figures/well-bodies.tex) 和 [xkcd Gravity Wells](https://xkcd.com/681/) 的等效高度定义。各天体分别取无穷远为零势，横向排列不表示日心距离。
[球外势曲线](../figures/well-profiles.tex) 取圆心的横坐标为各自原点，以 r/R 从 1 到 3 等分 60 段，画出 (±r, −HR/r)。两侧曲线在 (±R, −H) 处接到圆面，圆面内不画势。各排横纵同尺，中排、下排的长度分别为上排的 8 倍、16 倍。
[正文示意图](../figures/wells.tex) 以圆面最低点标出 −H。井壁在井口与水平线相切，在距井底 H/3 处与圆面相切，接点之间沿圆弧画出井底。下排的半径和井深均按上排的 8 倍绘制。井壁的三次 Bézier 曲线只作示意，不能据其斜率读出加速度。
各天体的花纹、朝向、环及阴影均为绘图示意。地球轮廓复用上文的 Natural Earth 1:110m 海岸线，正投影中心为东经 32°、纬度 0°，保留亚欧非大陆、南美东岸和主要岛屿，简化间距取半径的 0.016。南极白色冰盖为示意。

## 第三、四章　恒星、致密星和引力波

| 文件 | 出处与处理 |
| --- | --- |
| cyg61，cyg61_temperature，cyg61_calibration | Bessel 的天鹅座 61 星视差及 [Reid 与 Menten](https://arxiv.org/pdf/2009.11913)表 1 的复拟合。温度改正采用 Bessel 1840 年原刊，式 (1) 的转录差异见核查记录。改正系数与视差以角秒计。现代视差用于反标温度系数，不能作为独立预测。 |
| orion，lines，limb | [测光讲义第 51 页](https://oberon.roma1.infn.it/alessandro/astro2014/Astronomia014_5.pdf)的 V 星等和 B−V 颜色指数。两星温度及对数光度取[赫罗图所引文献](../chapters/structure.tex)的近似值，观测并非同时。谱线为以 nm 计的空气波长，Balmer 红移为教学设定，Na D 取 NIST 数值。临边昏暗采用 Hestroffer 与 Magnan（1998）表 1 所列 Pierce 与 Slaughter 在 579.88 nm 的系数，按升幂排列。 |
| sirius_positions，sirius_orbit，sirius_light | [Bond 等（2017）](https://arxiv.org/pdf/1703.10625)表 2、4、5 及恒星物理参数。17 个 Bessel 年历元，角距用角秒，位置角自北向东，单位度。到 2008 年用衍射尖峰定心，2010 年起取表列平均值。曲线投影已发表轨道，未用 17 个点重新拟合。质量由轨道、视差及 A 的半长轴计算，半径由光度与有效温度计算。 |
| hd209458，pulsar，b1913 | [Charbonneau 等](https://arxiv.org/pdf/astro-ph/9911436)图 1、2 和 [Mazeh 等](https://arxiv.org/pdf/astro-ph/0001284)表 1，采用例题给定的同一组恒星参数。双脉冲星 J0737−3039 的投影光行时与周期取 Kramer 等（2006），B1913+16 的周期、偏心率和质量取 Weisberg 与 Huang（2016），详见[恒星结构](../chapters/structure.tex)和[引力波](../chapters/waves.tex)。 |
| clusters，Pleiades，NGC2682 | [Gaia Collaboration（2018）](https://doi.org/10.26093/cds/vizier.36160010)表 2、表 A.3、表 A.4 和成员表，按 Source 与 DR2 精确匹配。用团视差计算距离模数，模型按团的 E(B−V) 加消光。昴星团 272 个成员，M67 为 1022 个。 |
| mist_tracks，mist_iso，mist_bc | [MIST v1.2](https://mist.science/model_grids.html)，太阳丰度、无自转。轨迹取初始质量 1、3、7、15 倍太阳质量的 EEP 202–707，太阳质量模型延至 1710。年龄以年、温度以 K、质量和光度以太阳单位计。等龄线在相同 EEP 按对数年龄插值，Gaia DR2Rev 星等的消光用 R_V = 3.1 的热改正表插值，禁止外推。 |
| calibrated_H，calibrated_L，filtered_H，filtered_L | LIGO 与 Virgo 经 [GWOSC](https://gwosc.org/events/GW150914/) 提供的 GW150914，DOI 10.7935/K5MW2F23，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。标定应变的样本序号从 GPS 1126259446 起按 4096 Hz 计。发表图 1 的滤波数据以秒和 10²¹ h 记录。对齐时 H1 前移 6.9 ms 并反号，在 250–450 ms 窗内插值求和。过零用完整窗口，折线简化只用于绘图。 |
| gw150914_frequency | [波形分析图 3](https://arxiv.org/abs/1608.01940)上的九个近似频率读数。分别取全部与最早五点，对频率的 −8/3 次幂随时间作含截距的等权直线拟合。这组读数与上一行的波形样本分开保存。 |

## 第五、六章　星系与宇宙学

| 文件 | 出处与处理 |
| --- | --- |
| [gravity_s2](gravity_s2.csv) | [GRAVITY 合作组（2019）](https://arxiv.org/abs/1904.05721)摘要中的银心距离、统计与系统不确定度，单位 pc。采用作者发表的轨道拟合结果，三项数值均换为 kpc。图中太阳相对银心的位置也使用这个距离。仅摘录论文报告的测量值，原文及图版权归原作者。 |
| mwgc.dat | [Harris 银河系球状星团星表](https://physics.mcmaster.ca/~harris/mwgc.dat)，1996，2010 年 12 月版。按原声明免费提供并保留原站链接。Part I 共 157 个星团，统计使用全样本，两幅投影使用同一空间窗口，坐标以 kpc 计。 |
| leavitt，m31_v1 | [Harvard Circular 173（1912）](https://www.hep.shef.ac.uk/cartwright/phy306/papers/leavitt1912.pdf)表 I 的 25 颗星，极大光和极小光星等分开等权拟合。[Hubble（1929）](https://articles.adsabs.harvard.edu/pdf/1929ApJ....69..103H)第 112 页表 I 的 V1，以 JD − 2420000 计日，共 60 行。按原表缩写记录底片号和质量，multiple 标记同夜多底片，带加号的星等记在 fainter_than，仅 m_pg 列的 36 次检出进入折叠。折叠参考时刻及周期见第 119 页表 III。 |
| delta_cephei，benedict，cepheid_calibration，direct | [Benedict 等（2007）](https://arxiv.org/pdf/astro-ph/0612465)表 2、11、12 的 δ Cephei 测光和视差、周光关系和已改正的绝对星等。标定表另存上行的 V1 参数。[DIRECT IV](https://arxiv.org/pdf/astro-ph/9902382)表 2，M31D 天区，保留缺 I 的 V5565、V7483，计算时跳过。对余下 36 颗的强度平均星等逐星求距离模数，保留离群点，分别报中位数、均值和样本标准差。 |
| [lab_plane](lab_plane.csv) | [Kalberla 等（2005）LAB 全天中性氢巡天](https://arxiv.org/abs/astro-ph/0504140)的 [Joachim Köppen 平滑版](https://portia.astrophysik.uni-kiel.de/~koeppen/JS/FITSviewerALL.html)，半功率波束宽度 1°。银纬 0°，银经 20° 至 70° 每 5° 取一列，LSR 视向速度 −80 至 160 km/s 每 2 km/s 一行。各列保留文件中的整数，亮温换算见下。公开页面和文件头未列单独的开放许可，此处仅摘录作图所用的科学读数，保留两级来源。 |
| apjaa3b0at1_mrt.txt，galaxy_model | [McClure-Griffiths 与 Dickey（2016）](https://content.cld.iop.org/journals/0004-637X/831/2/124/revision1/apjaa3b0at1_mrt.txt)表 1 的 748 组银经和终端速度。使用原文的太阳参数和拟合线，距离为 kpc，速率为 km/s。 |
| NGC3198，DDO154，coma，abell1689 | [SPARC](https://astroweb.case.edu/SPARC/Rotmod_LTG.zip)转动曲线前六列含观测误差及各质量分量的速度贡献。后发座星系团采用 Zwicky（1933）八个读数，分别统计全部和剔除标记项的结果。[Coe 等](https://arxiv.org/pdf/1005.0398)的 Abell 1689 等效环角半径和源红移用于第五、六章同一例题，三个角径距离均由第六章模型积分。 |
| hubble_1929 | [Hubble（1929）表 1](https://doi.org/10.1073/pnas.15.3.168)的 24 组距离和视向速度，保留负速度。group 列用 Virgo 标记四个室女座星系团成员，空白表示其余样本。讲义作过原点等权拟合，不重复原作的太阳运动求解。 |
| sn1997ex，aging，sn1996j，near，far | [Blondin 等（2008）](https://arxiv.org/pdf/0804.3595)表 2、3 的光谱年龄与变化率。[Riess 等（1998）](https://arxiv.org/pdf/astro-ph/9805201)表 4、5、10 的测光和距离模数。保留同日观测及空通带。用 27 个近邻样本确定共同零点。远处 10 个样本都画出，未确认的 1997ck 不计入残差均值。 |
| firas_monopole_spec_v1.txt，两份 COM_PowerSpect 开头的文本文件 | [COBE/FIRAS 单极谱](https://lambda.gsfc.nasa.gov/data/cobe/firas/monopole_spec/firas_monopole_spec_v1.txt)的波数、强度、残差和误差按文件头单位读取。[Planck PR3](https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/cosmoparams/) R3.01 的 TT 分箱谱和最佳拟合理论谱，峰位由未抽稀的理论谱求出。 |
| planck，desi | Planck 2018 TT,TE,EE+lowE+lensing 的背景参数和拖曳尺度，[DESI 2024 VI](https://arxiv.org/abs/2404.03002)表 1 五组各向异性 BAO 距离比和标准误差。讲义按相邻红移作梯形求积，未作含协方差的参数拟合。 |

## 更新大表的本地摘录

以下命令会覆盖对应的摘录。保留下载文件原名，先在独立目录准备原表，更新后重新运行本页开头的命令。
它们不会自动下载文件。

1. [extract.py](../analysis/extract.py) 读取同一目录的五份文件。用 [YaleBrightStarCatalog](https://github.com/brettonw/YaleBrightStarCatalog) 的 `bsc5-short.json` 和 SPARC 的 `Rotmod_LTG.zip`。VizieR 导出 `J/A+A/616/A10/tablea1a`、`tablea1b` 的 Source、Cluster 两列，拼接为 `members.tsv`。再按 [structure_data.py](../analysis/structure_data.py) 开头的中心、半径、视差及星等限制查询 `I/345/gaia2`，只导出 Source、Gmag、BP-RP，分别保存为 `m45.tsv` 和 `m67.tsv`。源编号以原始十进制字符串传递。
2. [mist_extract.py](../analysis/mist_extract.py) 读取解包后的 [EEP 轨迹](../analysis/stellar_tracks.py)、[UBVRIplus 等龄线和热改正表](../analysis/cluster_isochrones.py)，下载地址在这两份脚本开头。保留太阳丰度、无自转目录及 `fehp000.UBVRIplus`。按列名选取物理量，保留原始 EEP 编号。
3. [gw150914.py](../analysis/gw150914.py) 开头列出两站 32 秒 V2 文件和两份发表图的完整下载地址。先提取时间窗口，再用同一脚本复算过零点。
4. 重绘赫罗图时，按 [stellar_hr.py](../analysis/stellar_hr.py) 开头的三个 VizieR 查询依次保存为 `hip.tsv`、`mdwarf.tsv` 和 `wd.tsv`。保留列名、单位和分隔行。对应 McDonald 等、Morrell 与 Naylor、Kilic 等星表。此次导出分别为 86966、15718、1772 行，落入图框 86963、15718、1768 行。三份星表的入选条件不同，图中点密度不能直接用作空间数密度。

```sh
python3 Astronomy/analysis/extract.py /path/to/catalogues
python3 Astronomy/analysis/mist_extract.py /path/to/unpacked-mist
python3 Astronomy/analysis/gw150914.py --extract /path/to/gwosc
```

### 恒星光谱与双星计时图

[Pickles（1998）](https://doi.org/10.1086/316197)的经验光谱由多份观测合成。
[pickles.csv](pickles.csv) 摘取 [STScI TRDS UVKLIB](https://www.stsci.edu/hst/instrumentation/reference-data-for-calibration-and-tools/astronomical-catalogs/pickles-atlas.html) 中编号 1、5、9、16、26、36、40 的主序星模板，依次为 O5、B3、A0、F5、G2、K5、M2。
第一列为原文件的波长（Å），其余七列为按 V 星等为零标定的通量密度（erg cm⁻² s⁻¹ Å⁻¹）。
仅取 3800–5300 Å，每 5 Å 一点，未将模板当作单颗星的一次曝光。
[stars.py](../analysis/stars.py) 换算为 nm，对 390–520 nm 每个采样点取含两端的 41 点窗口，除以从小到大第 37 个值，仅用于目测不同谱线的对比度。
该上包络不能代替测等值宽度时所需的连续谱。氢线位置沿用 lines.csv。
同一脚本还用投影圆重叠面积计算示例食双星的光变，食甚时哪颗星在后方由轨道相位决定。

[b1913_plot.csv](b1913_plot.csv) 是从 [Weisberg、Nice 和 Taylor（2010）](https://arxiv.org/pdf/1011.0718#page=14) 图 2 提取的矢量图形坐标，依次为点心横、纵坐标和误差棒的下、上端纵坐标，均用图中局部坐标单位。
[relativity.py](../analysis/relativity.py) 用有标值的首末刻度作线性变换，得到日历年和相对等周期预报的秒数。
抛物线另用 b1913.csv 的参数复算，取原图起点约 1974.8 年为零点。精确周期变化率和运动学改正采用正文所引后续论文的报告值。

这两份小表为科学数据摘录，原库和原文未在所用文件中另标开放许可，保留各自来源和署名。日常构建直接读 CSV。
重新提取时从 [TRDS 目录](https://ssb.stsci.edu/trds/grid/pickles/dat_uvk/) 保存上述七个 pickles_uk_编号.fits 文件，另存上述 arXiv PDF。
在装有 pypdf 的环境中运行以下命令。核查版次、刻度与位次后再复算。

    python3 Astronomy/analysis/extract_atlas.py /path/to/fits /path/to/1011.0718.pdf
    make ast

### 银河系中性氢谱线

保存 [lab1deg.fit](https://portia.astrophysik.uni-kiel.de/~koeppen/JS/data/lab1deg.fit)，在仓库根目录执行

    python3 Astronomy/analysis/lab_plane.py /path/to/lab1deg.fit
    make ast

提取脚本先核验原文件的 SHA-256，再按[发布者的读图程序](https://portia.astrophysik.uni-kiel.de/~koeppen/JS/scripts/FITSviewer.js)所用的零起点坐标提取银道面切片。
每列的亮温为 (70 + 0.0025 × 原整数) K。没有另作平滑、插值、速度改正或基线扣除。
折线保留负的噪声读数，色图按最近的整 K 着色，色标范围为 0 至 140 K。
日常构建从 CSV 复算单方向谱线、谱峰和银经–速度图。后文的终端速度和转动曲线独立来自 McClure-Griffiths 与 Dickey 的表 1。

### 教学模型与模拟图像

用 `make ast AST_FLAGS="--views"` 重画以下图像并校验，图册另行叠加标注。
金星、平动点附近的速率、太阳剖面、恒星演化、星系速度场、最后散射面和声波壳层由[矢量绘图程序](../analysis/vector_view.py)写成单页 PDF。
三角网格沿模型的分界面和曲线布置，在顶点间插值颜色。等速线另画成路径。其余模拟图像保留 PNG。
日常构建核对图像、生成程序及其输入的摘要，复算恒星半径、脉冲星的几何与脉冲曲线、吸积盘两条标注光路及银河系的天体位置。

- [月球](../analysis/lunar_views.py)在同一球面上设置月海、撞击坑和辐射纹，分别从地球方向和轨道北侧作正投影。纹理用来辨认方位，不作月面测绘。
  月相从朔起每隔 45° 取一幅，用太阳方向与月面法线夹角的余弦确定昼夜。略去天平动，提亮夜面。同步自转图只表示方位，不画昼夜。
- [金星视圆面](../analysis/venus_views.py)与俯视图共用圆轨道模型，日心距离比取 `q = 0.72`，日心经度差取 22°、arccos q、90°、141°。
  对每个可见面元按入射角判断明暗，向日方向统一朝右。视直径及下方横线的长度均与地心距离 s 成反比。亮面面积由相位角计算，云层纹理和亮度不作测光用。
- [Halley 彗星的彗尾](../analysis/comet_tail.py)与[全轨道](../analysis/planetary_orbits.py)共用 [halley.csv](halley.csv) 的轨道要素。
  在近日点前 0 至 28 天释放尘粒，初速度相对彗核为零。取辐射压与太阳引力之比 β 为 0.06 至 1，按太阳引力参数乘以 `1 − β` 后的中心力，用速度 Verlet 法分 256 步积分到彗核过近日点的同一时刻。
  Finson–Probstein 模型的假设见 [Hainaut 等（2014）](https://www.aanda.org/articles/aa/pdf/2014/03/aa22864-13.pdf#page=7)。释放时段和 β 的范围为教学设定。尘埃亮度、彗发和沿反太阳方向展开的离子尾均为示意，未拟合某次回归的照片。
- [平动点附近的速率](../analysis/jacobi_view.py)与[零速度曲线](../analysis/gravity.py)共用质量分数、势函数和 Jacobi 常数。
  以两星间距为单位，两个局部图都取 x 从 0.39 到 0.79，y 从 −0.12 到 0.12。浅紫色标出 `2U < C_J` 的禁区，其余位置按 `√(2U − C_J)` 着色，速率单位为 an，等速线间隔为 0.2。
- [太阳剖面](../analysis/solar_cutaway.py)取正文日震学结果，将对流区底部置于 0.713 个太阳半径处，正投影剖开的球体。
  光球米粒、黑子和对流胞采用示意纹理。颜色未按温度或出射强度标定，辐射扩散的步长已放大。
- [恒星演化](../analysis/stellar_fuel.py)与[赫罗图上的演化轨迹](../analysis/stellar_tracks.py)共用 MIST 的 [mist_tracks.csv](mist_tracks.csv)。
  初始质量取一个太阳质量，取 EEP 350、600、650、950、1710 为五个代表时刻。由光度和有效温度算出太阳半径单位下的半径，绘制星体时取其六次方根。
  表面纹理、外流和内部燃烧区为示意。下排分别放大核心，层厚和颜色不代表模型的径向剖面。
- [吸积盘](../analysis/accretion_disk.py)在无自转黑洞的赤道面放置几何薄、光学厚的盘。
  [轨道计算](../analysis/relativity_curves.py)给出倾角和内、外半径。以引力半径为单位，画面向右为 X，向上为 Y，纵向范围为 −13 至 15，横向为 −28 至 28。
  每条光线从无穷远处出发，按正文的类光轨道方程积分到视界或重新逸出。按次序检查前三次赤道面交点，取首个落在发光区内的交点，忽略更高阶像。
  上、下两层标注指向给定半径处的同一方位。两条射线的像面方位差 π，分别在第一次和第二次穿过赤道面时遇到盘。
  取各向同性的局部全波段比强度轮廓 `(r_in/r)^3 [1 − √(r_in/r)]`，在外缘平滑衰减，叠加随方位变化的条纹。条纹为固定的教学纹理，未模拟随时间演化的气体。
  对绕轴作正向圆周运动的气体，频率比 `g = √(1 − 3/r)/(1 + X sin i / r^(3/2))`。按沿光线不变的比强度与频率三次方之比，全波段比强度乘以 `g^4`，参见 [Gralla、Holz 与 Wald（2019）式 (10)–(11)](https://arxiv.org/pdf/1906.00873#page=6) 中的频率积分。该文例图采用的发射模型不同。
  显示时压缩动态范围并加柔光，颜色不代表观测波段或温度。光路的直观对照见 [NASA / Jeremy Schnittman](https://svs.gsfc.nasa.gov/13326/)。
- [银河系](../analysis/galaxy_views.py)采用同一组棒、核球、盘、旋臂和恒星晕的面亮度模型。
  侧视时沿 y 积分，按每种成分的高度分布铺开，保留每一列的投影亮度后，再调节各成分的显示对比度。尘埃遮光、星点和色彩用于示意，旋臂位置、尺度高度与恒星晕范围不作拟合。
  两个窗口均跨 40 kpc，中心为银心。星团和太阳的标记由图册按横坐标 `x − R₀`、纵坐标 `y` 或 `z` 定位，标记大小无物理含义。
  NGC 5466 取自与星团散点图相同的 [Harris 表](mwgc.dat)，不使用该表假定的银心距。
- [星系速度场](../analysis/velocity_field.py)在 [NGC 3198](NGC3198.csv) 的 SPARC 圆周速率之间线性插值，中心补零，径向止于最外一个数据点。
  取倾角 60°，由投影位置还原盘面内的半径和方位角，再投影视向速度。色标和等速线均以星系中心为零点，单位 km/s。倾角是教学设定，图像是模拟结果。
- [点质量透镜](../analysis/lens_images.py)按薄透镜方程将每个像面像素反向映射到同一个模拟星系，保留对应面元的面亮度。
  以 Einstein 角半径为单位，源半径取 0.14，中心偏移依次取 0.9、0.35 和 0。上排按下排 4.5 倍的线性尺度，比较第一种情形下的内像、源和外像。旋臂和两处亮斑用于辨认像的取向。
  同一程序另绘制薄透镜光路图中标记透镜中心 $L$ 的前景星系。星系的大小、倾角和旋臂仅作示意，不参与光路计算。
- [弱透镜剪切](../analysis/shear_field.py)用同一批 105 个随机取向的模拟星系作对照。固定每个星系的中心，略去共同的各向同性因子 `1/(1 − κ)`。
  在各自的局部坐标系中，径向与切向的像尺寸分别乘以 `1/(1 + g_t)` 和 `1/(1 − g_t)`，取 `g_t = 0.20` 夸大形变。这里只比较形状，未作整个星系团的透镜映射。
  两幅图按同一星系的源平面亮度分布采样，保留对应的旋臂和亮斑。各星系的亮度逐像素相加，再统一调节显示对比度。
  星场保存为 PNG，避免 PDF 阅读器在翻页和缩放时逐个绘制星系的渐变网格。标注仍由 TikZ 绘制。
  分别将每个模型星系的椭圆轮廓投影到这两个方向，统计切向投影较宽的星系数。用模型轮廓计数，不对渲染后的旋臂和亮斑作图像测量。
- [最后散射面和声波壳层](../analysis/cosmic_shells.py)沿过球心的斜面剖开。蓝色表示今天收到的微波光子最后散射的位置分布，青色表示局部密度峰激发的压缩波。
  较早波前的半径取较晚波前的一半。两图的外半径分别归一，厚度、纹理和颜色均为示意。

[食双星](../analysis/stars.py)的视圆面与光变曲线共用半径比和星心间距，设两星圆面各自均匀发光，以两圆重叠面积乘以后方恒星的面亮度计算损失的通量。
每周取 400 个等时间隔，图中主食和次食标出的数值为食甚时的总通量与食外总通量之比。

[脉冲星](../analysis/pulsar.py)直接生成矢量图的坐标。磁轴和视线与自转轴分别成 42° 和 51°，圆锥波束半张角为 16°。
以视线与磁轴的夹角等于半张角确定脉冲起止相位。波束内的强度取夹角余弦与边缘值之差的平方，峰值归一。这组角度和脉冲轮廓均为教学设定。

## 附录与天体索引

附录和正文共用 [bright_stars.csv](bright_stars.csv)、《亮星星表》的 HR 号和太阳系轨道要素。
[star_fields.py](../analysis/star_fields.py) 提供星位、球面角距、方位高度、投影和分图归属。
在电子版中从星表点图号即可打开相应的分图，图号也适用于纸本。
年表和天体索引的页码取自正文图表、段落和公式的交叉引用。

| 范围 | 本地资料、选取和校核方法 |
|---|---|
| A 全天星图 | [星图说明](atlas_notes.md)列出八十八星座的边界、标签、季节与时刻、亮度限及局部图的选样。 |
| B、C 星官与亮星 | [星名对照说明](asterisms_notes.md)列出 Stellarium Chinese、HYG 和 V/50 的版本与分组、原始文件摘要、提取方法、异名及缺失成员。 |
| D 古代天象 | [岁差系数](precession_angles.csv)和[火星星历](mars_643.csv)用于[复算](../analysis/reading_sky.py)。固定暮光、地平高度和星历时刻是为比较而作的假设。历日、坐标和文献异文见[核查记录](audit.md#附录天象复原和观测资料)。 |
| E 月面和太阳系 | [月面图与行星、卫星说明](moon_atlas_notes.md)记录 Clementine 图像、坐标、着陆点、各历表字段与密度复核。 |
| F 常数与换算 | [common.py](../analysis/common.py)采用 SI 定义值、[NIST 常数](https://physics.nist.gov/cuu/Constants/)、[JPL 天文参数](https://ssd.jpl.nasa.gov/astro_par.html)中的太阳引力参数和天文单位。太阳标称半径、温度沿用 [stars.py](../analysis/stars.py)。标称光度及秒差距定义见 [IAU 2015 B2、B3](https://www.iau.org/static/resolutions/IAU2015_English.pdf)。光年用儒略年。 |
| G 观测资料 | [Messier 选表](messier.csv)含 16 个目标，和 A、B、D 相应目标共用中心坐标。另见[四幅 Hubble 照片的原图与署名](../figures/observations/README.md)。 |

### 复核火星星历和深空天体原表

以下是可选的原始文件核对。下载并保存 [Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) 和 [SEDS](https://messier.lamost.org/seds/seds.org/messier/en/data1.html) 返回的原文，在仓库根目录运行。日常编译和测试不发起查询。
```sh
curl -fsSG --max-time 50 'https://ssd.jpl.nasa.gov/api/horizons.api' \
    --data-urlencode 'format=text' \
    --data-urlencode 'COMMAND=4' \
    --data-urlencode 'CENTER=500@399' \
    --data-urlencode 'OBJ_DATA=NO' \
    --data-urlencode 'EPHEM_TYPE=OBSERVER' \
    --data-urlencode "START_TIME='JD1955980.166666667'" \
    --data-urlencode "STOP_TIME='JD1956036.166666667'" \
    --data-urlencode "STEP_SIZE='1 d'" \
    --data-urlencode 'QUANTITIES=1' \
    --data-urlencode 'ANG_FORMAT=DEG' \
    --data-urlencode 'CSV_FORMAT=YES' \
    --data-urlencode 'CAL_TYPE=MIXED' \
    --data-urlencode 'EXTRA_PREC=YES' -o /tmp/mars-643.txt
curl -fsSL 'https://messier.lamost.org/seds/seds.org/messier/en/data1.html' -o /tmp/messier-seds.html
python3 -B Astronomy/analysis/check_reference_sources.py /tmp/mars-643.txt /tmp/messier-seds.html
```

该命令按日期比对全部 57 行赤经、赤纬，按 M 号逐字段比对从 NGC 号至角径的 16 行资料。
距离与中文名称的来源另列在核查记录中。更换星历版本时须核对目标、日历、时标和新旧星位。
