# 天文学卷手录数据核查记录

本次逐项核查原有 46 张小表的 362 行，补回 M31-V1 的 24 行和 DIRECT 的 2 行后共 388 行。
另为月全食地图补录并核查 2011 年食甚时的 1 行历表参数，为木卫视场图补录并核查 4 行轨道参数。
此后行星轨道表由四行补至八行，合入原水星进动表的一行参数。
下表行数不含表头。文件链接指向逐行数值，右栏给出原表位置、用于配对的键和筛选条件。
校对按原表的精度、单位和列义进行。扫描页按栏读，特别检查负号、空格、尾零、表下注和跨页续表。
可提取文字的多行表另按星名、历元或原表顺序逐行比对。括号中的误差按原文定义读取。

核查对象是讲义所用的文献摘录。作者的测量值、拟合结果和后人的复分析分别注明。
引用原著时以可查的版本为准，例如《元史》用校点文本，Kepler 用文集中的拉丁文原表。
星历、手册和星表按注明的发布版本核对。照片和曲线只能核到作者报告值或图面精度。
由脚本批量截取的 CSV、原始机器可读表、模型和底图另见[复算与提取说明](README.md)。这些文件不计入手录行数。

## 历法、日月食与行星运动

张衡《灵宪》摘句据[《文献通考》四库全书本卷二百八十“日月”条](https://zh.wikisource.org/zh-hant/文獻通考_(四庫全書本)/卷280)所引“張衡靈憲曰”一段。
[《古今图书集成》乾象典第三十六卷电子本](https://zh.wikisource.org/zh-hant/欽定古今圖書集成/曆象彙編/乾象典/第036卷)作“蔽於他也”，此处从《文献通考》作“蔽於地也”。
正文随本卷转写为简体，“闇虛”作“暗虚”，标点为今加，省略号处为“在星星微”四字。

| 文件 | 行数 | 原文定位与核查结果 |
| --- | ---: | --- |
| [yuan](yuan.csv) | 3 | [《元史》卷五十二](https://zh.wikisource.org/zh-hans/元史/卷052)，至元十四年十一月己亥、丙午、丁未。丈以下逐位折尺，三项依次为 79.4855、79.5410、79.4550。首末之差为 0.0305 尺，与校注所改的“毫”相合。依原法先取 35 整刻，余 765 刻，得 432 刻半。 |
| [periods](periods.csv) | 1 | [NASA 月球轨道](https://eclipse.gsfc.nasa.gov/help/moonorbit.html)核恒星月及交点周期，[食周期](https://eclipse.gsfc.nasa.gov/SEsaros/SEperiodicity.html)核朔望月、交点月、近点月。[JPL 参数表](https://ssd.jpl.nasa.gov/astro_par.html)核恒星年，[香港天文台年历][hko]说明核回归年。七项均为平均值，18.6 年换日时取儒略年。 |
| [almanac](almanac.csv) | 4 | [香港天文台《2025 年年历》][hko]第 22、24 页，香港时间。7 月 22 日大暑补齐 21:29，7 月 25 日朔 03:11，8 月 23 日处暑 04:34、朔 14:07。日界按 UTC+8。 |
| [lunar_parallax](lunar_parallax.csv) | 1 | [Cunow 图 1–5 及图前说明](https://www.pretoria-astronomy.co.za/pdf/parallax.pdf)，作者报告两月心相距 1.7 个月径，23:00 SAST 换为 21:00 UT。[IMCCE 第 1–2 页](https://www.imcce.fr/newsletter/docs/eclipselune_juin2011.pdf#page=2)核食甚和全食终的时刻、两组经纬度及月面、本影直径。补存两端南纬的角分。[NASA 食图](https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2011Jun15T.pdf)太阳半径 15′44.7″，换为 15.745′。Pretoria、Riesa 用城市近似坐标，未取得相机的精确站址。 |
| [eclipse_elements_1973](eclipse_elements_1973.csv) | 6 | [NASA/GSFC 根数表][bes]，x、y、d、μ、l₁、l₂ 六列转为六行，逐项核对正负号和幂次。原多项式没有的高次项按零系数补齐。 |
| [eclipse_geometry_1973](eclipse_geometry_1973.csv) | 1 | [同表][bes]的参考时刻 12 h TD、ΔT 43.8 s、两影锥半角正切。路径表用 UT，须换时标。 |
| [eclipse_path_1973](eclipse_path_1973.csv) | 5 | [NASA 路径表](https://eclipse.gsfc.nasa.gov/SEpath/SEpath1951/SE1973Jun30Tpath.html)的 10:00、11:00、11:30、12:00、13:00 UT。中心、北界、南界各核经纬度，西经取负。另核带宽及分秒换算的持续时间。十进制度的小数位用于换算，原表只列到 0.1′。 |
| [concorde_1973](concorde_1973.csv) | 28 | [Liebenberg，《Mach 2》2018 年 6 月第 5 页](https://mach-2-magazine.co.uk/wp-content/uploads/2018/06/Mach-2-magazine-Jun-2018.pdf#page=5)的洛斯阿拉莫斯航迹图。依飞行方向逐点回投到 5° 经纬网，用相邻网格双线性插值独立检查三次多项式的读图结果。与点线的偏离约在 0.2° 内，0.1° 是记录步长。没有各点时刻或机载定位日志。 |
| [eclipse_geometry_2011](eclipse_geometry_2011.csv) | 1 | [IMCCE 第 1 页](https://www.imcce.fr/newsletter/docs/eclipselune_juin2011.pdf)食甚参数，按原表精度核地影中心和月心赤经、地影中心赤纬、月球和太阳赤道地平视差。图中时刻沿用第 2 页的 0.1 分精度，与两地摄影的 21:00 UT 区分。 |
| [eclipse_moon_2024](eclipse_moon_2024.csv) | 1 | 旧图存档。[EclipseWise 月偏食表](https://www.eclipsewise.com/lunar/LEprime/2001-2100/LE2024Sep18Pprime.html)食甚行。恢复 UT1 02:44:14.1。核对西经 42°03.1′、南纬 2°35.4′、地平视差 1°01′20.4″。 |
| [mars_track](mars_track.csv) | 27 | [Horizons 星历][mars]，火星 MAR085、地心 DE405，UT 零时。21 个十日点及 5 个加密点由赤经、赤纬转算后与旧黄经、黄纬在 0.001° 的显示精度内相符。五个日期为 2022-10-24、11-03、11-13、2023-01-13、01-22。余一旧点 (85.293°, 0.437°) 介于 10 月 30、31 日的零时位置之间，来源时刻不明，改用 31 日原表坐标，得 (85.293°, 0.460°)。标记点仍只有 21 个。 |
| [mars_quadrature](mars_quadrature.csv) | 4 | [同一星历][mars]中 S-O-T 列，2022-08-27、28 及 2023-03-16、17。恢复四位小数，前两行递增、后两行递减，各跨过 90°。 |
| [tycho](tycho.csv) | 2 | [Kepler《新天文学》卷四第 42 章，文集 III 第 277 页](https://publikationen.badw.de/de/002334739/002334739.pdf#page=274)表首两行。按原表保留午后时刻和宫内角。双鱼、摩羯宫的太阳位置转为地球黄经 159°22′37″、115°21′16″，狮子、天秤宫的火星位置为 135°12′30″、182°08′30″。[UCA 表 I](https://faculty.uca.edu/saustin/3110/mars.pdf#page=9)仅到分。采用 Kepler 归算表，未将它当作 Tycho 的现场原簿。 |
| [synodic](synodic.csv) | 3 | [NASA CR-61338 表 1-1](https://ntrs.nasa.gov/api/citations/19710004632/downloads/19710004632.pdf#page=6)，1960 年 1 月 1.5 日 ET。核金、火、木星会合周期和半长轴。补全金星的 0.7233 au，教学推导仍从大距角求半径。 |
| [galilean](galilean.csv) | 4 | [NASA，The Galilean Moons of Jupiter，LG-2013-07-574-HQ，JPL 400-1489M，07/13，第 2 页](https://www.nasa.gov/wp-content/uploads/2009/12/moons_of_jupiter_lithograph.pdf#page=2)。按英文卫星名逐行配对 Mean Distance from Jupiter 和 Orbital Period (Earth Days) 两表。距离取千米栏，去掉千位分隔符，保留原表尾零。未用括号内的英里数或中间一表的卫星半径。周期保留三位小数。两列均用该版数值，初相位为教学设定。 |
| [planetary_orbits](planetary_orbits.csv) | 8 | [JPL 表 1][jpl]每颗行星首行六个要素和次行的六个变化率，地球用 EM Bary。逐项核对 NASA 行星资料 Orbital parameters 的 Sidereal orbit period (days)（[金星][venus]、地球对照栏、[火星][marsfact]、[木星][jupiter]）。新增[水星][mfact] 87.969、[土星][sfact] 10755.699、[天王星][ufact] 30685.400、[海王星][nfact] 60189.018 日，保留末尾零。水星进动例题沿用首行 0.38709927 au 和 0.20563593。旧比例不能由所引两表一致复现。改存 au 和日，以地月质心半长轴和地球恒星年分别归一化。木星两比值由 5.20290、11.86169 改为 5.20287、11.86179。 |
| [halley](halley.csv) | 1 | [Horizons 要素输出](https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=%2790000030%27&CENTER=%27500%4010%27&EPHEM_TYPE=ELEMENTS&REF_PLANE=ECLIPTIC&OUT_UNITS=AU-D&TLIST=2446470.5)的 1986-02-09 00:00 TDB 行（JPL#75）。取 SOE 后的 EC、A 和 PR，未采用文件头 1968 年初始解。以 a(1±e) 独立核对 QR = 0.5871034488173393 au、AD = 35.29856783146212 au。 |
| [well_bodies](well_bodies.csv) | 12 | [行星表](https://ssd.jpl.nasa.gov/planets/phys_par.html) Mercury 到 Neptune 逐行核 Mean Radius 和 Mass 及各自误差，未取赤道半径。以 Escape Velocity 栏复核地球、木星、土星的 11.19、60.20、36.09 km/s。[卫星表](https://ssd.jpl.nasa.gov/sats/phys_par/)按 301（DE440）、501、503（JUP365）、606（SAT441）取 Mean Radius 和 GM 及误差。月球取表列 4902.800 km³/s²，另用 [JPL 常数表](https://ssd.jpl.nasa.gov/astro_par.html)的 4902.800118 复核井深。 |

用 [Horizons](https://ssd.jpl.nasa.gov/horizons/) 独立核对轨道图的投影，取 VECTORS、CENTER=500@10、REF_PLANE=ECLIPTIC、OUT_UNITS=AU-D、TLIST=2461200.5，无光行时修正。
地月质心（3）和木星系统质心（5）用 DE441，平面位置与表 1 近似解的距离分别约 0.000084 和 0.00284 au。
4 Vesta（JPL#36）和 624 Hektor（JPL#139）的两分量分别为 (2.2690281474, −0.5440517025)、(−5.0443289540, −0.8021940405) au，与 SBDB 密切要素复算相差均小于 0.00000001 au。选样和完整查询见[数据说明](README.md#太阳系轨道图与第三定律)。

[hko]: https://www.hko.gov.hk/tc/gts/astron2025/files/HKO_almanac_2025.pdf
[bes]: https://eclipse.gsfc.nasa.gov/SEbeselm/SEbeselm1951/SE1973Jun30Tbeselm.html
[mars]: https://spider.seds.org/spider/Mars/Eph/me2022.txt
[jpl]: https://ssd.jpl.nasa.gov/planets/approx_pos.html
[mfact]: https://nssdc.gsfc.nasa.gov/planetary/factsheet/mercuryfact.html
[sfact]: https://nssdc.gsfc.nasa.gov/planetary/factsheet/saturnfact.html
[ufact]: https://nssdc.gsfc.nasa.gov/planetary/factsheet/uranusfact.html
[nfact]: https://nssdc.gsfc.nasa.gov/planetary/factsheet/neptunefact.html
[venus]: https://nssdc.gsfc.nasa.gov/planetary/factsheet/venusfact.html
[marsfact]: https://nssdc.gsfc.nasa.gov/planetary/factsheet/marsfact.html
[jupiter]: https://nssdc.gsfc.nasa.gov/planetary/factsheet/jupiterfact.html

## 恒星与引力波

| 文件 | 行数 | 原文定位与核查结果 |
| --- | ---: | --- |
| [cyg61](cyg61.csv) | 3 | [Bessel 1838，第 157 页](https://articles.adsabs.harvard.edu/pdf/1838MNRAS...4..152B#page=6)，依次为 a、b、联合解。恢复 0.3690 ± 0.0283、0.2605 ± 0.0278、0.3136 ± 0.0202 角秒。旧值来自 [Reid 与 Menten 表 1][reid]的三位数转引。后两列仍用该表的复拟合和误差。联合解换算为 3.19 pc。等权平均 0.31475″ 仅用于比较。 |
| [cyg61_temperature](cyg61_temperature.csv) | 3 | [Bessel 1840，AN 第 402 号两栏](https://articles.adsabs.harvard.edu/pdf/1840AN.....17..257B#page=9)与[同年 MNRAS 第 55 页](https://articles.adsabs.harvard.edu/pdf/1840MNRAS...5...55B)互校。a 的系数在两刊均为 −0.0756，[现代论文式 (1)][reid]转录为 −0.0758。改从原刊。b 和联合式的两项均相符。另录中误差，未把观测权重当作视差误差。 |
| [cyg61_calibration](cyg61_calibration.csv) | 1 | [Reid 与 Menten 第 2 页](https://arxiv.org/pdf/2009.11913#page=2)所引 Gaia 2018 结果 0.28615 ± 0.00006 角秒和两颗参考星的近似视差。原取表 1 的 0.286″，现在先用全文精度求 k。参考星值用于比较，不参与反标。未重做 Gaia 星表解算。 |
| [orion](orion.csv) | 2 | [Sapienza 讲义第 51 页](https://oberon.roma1.infn.it/alessandro/astro2014/Astronomia014_5.pdf#page=51)按星名配对。原列为 V 和 B−V，改由两列之和求 B，仍为 0.11、2.26。温度及光度分别核 [Moravveji 等](https://doi.org/10.1088/0004-637X/747/2/108)和 [Neuhäuser 等](https://arxiv.org/pdf/2207.04702#page=18)的估值。参宿四取 197 pc 对应的 4.90。两星测光为教材代表值，缺原始曝光记录。 |
| [lines](lines.csv) | 6 | [NIST H I](https://physics.nist.gov/PhysRefData/Handbook/Tables/hydrogentable2.htm) 与 [Na I](https://physics.nist.gov/PhysRefData/Handbook/Tables/sodiumtable3.htm) 空气波长，Å 除以 10 得 nm。Hδ、Hγ 直接核，Hβ、Hα 各有三支，按表列相对强度 3∶1∶6 检算得 486.132918、656.279686 nm，与讲义代表值圆整相符。未分辨谱线的中心还取决于线形和仪器。Na D₂、D₁ 分别为 588.9950、589.5924 nm。 |
| [limb](limb.csv) | 1 | [Hestroffer 与 Magnan 第 338–339 页](https://www.physics.hmc.edu/faculty/esin/a101/limbdarkening.pdf)表 1 的 PS 行，六系数逐列核至末位，保留负号。表头印作 5798.8 nm，与正文及后表的 579.88 nm 矛盾，沿用正文波长。核查的是该文所列拟合系数。 |
| [sirius_positions](sirius_positions.csv) | 17 | [Bond 等表 2][bond]，按 Bessel 年配对角距、J2000 位置角及各自误差。前 12 行取 1997.2137 至 2008.0072 的 spike fit，后 5 行取 2010.6697 至 2016.6361 的 average。同一历元的两种定心结果未再计入。 |
| [sirius_orbit](sirius_orbit.csv) | 9 | [Bond 等表 4、5][bond]，七个相对轨道参数以及表 5 标 Adopted 的视差和 A 分量半长轴，九项均核误差。 |
| [sirius_light](sirius_light.csv) | 1 | [Bond 等第 14–17 页][bond]，按 A、B 次序配对温度和光度。白矮星 B 的光度为 0.02448 倍太阳光度。 |
| [clusters](clusters.csv) | 2 | [Gaia Collaboration 2018](https://arxiv.org/pdf/1804.09378)表 2 取 E(B−V)，表 A.3 的 Pleiades 和表 A.4 的 NGC 2682 分别给出团视差 7.364、1.1325 mas。表 2 的距离模数未当作视差。 |
| [hd209458](hd209458.csv) | 1 | [Mazeh 等表 1](https://arxiv.org/pdf/astro-ph/0001284)核周期和速度半振幅。[Charbonneau 等图 1、2 及正文](https://arxiv.org/pdf/astro-ph/9911436)核半径和倾角，恒星质量、半径均为该次凌星拟合采用的 1.1 倍太阳值。 |
| [pulsar](pulsar.csv) | 1 | [Kramer 等表 1](https://arxiv.org/pdf/astro-ph/0609417#page=21)核 A、B 的 x 与 Shapiro 参数 s，公转周期由 0.10225156 恢复至 0.10225156248 日。x 的误差为 0.000001、0.0016 秒，周期末位误差 5，s 的上下误差不对称（+0.00016、−0.00039）。 |
| [b1913](b1913.csv) | 1 | [Weisberg 与 Huang 表 2、§4.3](https://arxiv.org/pdf/1606.02744#page=4)，恢复原表 0.322997448918(3) 日、偏心率 0.6171340(4)。两质量 1.438、1.390 的误差各为 0.001 倍太阳质量。27907 秒只作展示。 |
| [gw150914_frequency](gw150914_frequency.csv) | 9 | [波形分析图 3](https://arxiv.org/pdf/1608.01940#page=3)按时间顺序复读前九处标注。频率依次为 42、47、50、43、55、71、74、86、120 Hz。第四点确有回落。横轴在 340–430 ms 间按刻度线性读至整毫秒，未据平滑曲线调整读数。 |

[reid]: https://arxiv.org/pdf/2009.11913#page=3
[bond]: https://arxiv.org/pdf/1703.10625

## 星系和宇宙学

| 文件 | 行数 | 原文定位与核查结果 |
| --- | ---: | --- |
| [leavitt](leavitt.csv) | 25 | [Harvard Circular 173，表 I](https://www.hep.shef.ac.uk/cartwright/phy306/papers/leavitt1912.pdf#page=2)，左栏 HV 1505 至 1492 共 13 行，右栏 HV 1400 至 821 共 12 行。按 HV 核周期和大、小光星等，保留原表的暂定值。HV 821 周期恢复为 127.0 日。 |
| [m31_v1](m31_v1.csv) | 60 | [Hubble，ApJ 69，第 112 页表 I](https://articles.adsabs.harvard.edu/pdf/1929ApJ....69..103H#page=10)的变星 1 栏，从 4085.4 至 5091.5。按 [第 118 页表注](https://articles.adsabs.harvard.edu/pdf/1929ApJ....69..103H#page=16)区分 36 次检出、11 次比表列星等更暗和 13 处空栏。补底片号、质量及同夜多片标志。4114.4、4177.4、4680.6 恢复 19.0。底片号照排，未猜补省略的字母。 |
| [cepheid_calibration](cepheid_calibration.csv) | 1 | [Benedict 等][ben]式 (11) 和表 12 的 B07 栏，核颜色系数、W 零点及斜率。[Hubble 第 119 页表 III](https://articles.adsabs.harvard.edu/pdf/1929ApJ....69..103H#page=17)第 1 行核 V1 历元 3823.0 和周期 31.390 日。 |
| [delta_cephei](delta_cephei.csv) | 1 | [Benedict 等][ben]表 2 的周期和平均 V，表 11 的消光、绝对视差及误差，表 12 的 B07 栏取 V 斜率和零点。 |
| [benedict](benedict.csv) | 10 | [Benedict 等][ben]表 2 的 log P 对表 11 的 M_W(VI)。两组各五颗，ℓ Car 至 X Sgr、Y Sgr 至 RT Aur。补入星名和逐星标准误差，保留原文已作改正的绝对星等。 |
| [direct](direct.csv) | 38 | [DIRECT IV 表 2](https://arxiv.org/pdf/astro-ph/9902382#page=19)，按 D31D 编号核 P、强度平均 V 和 I。补回 V5565、V7483 的周期和 V，I 留空。36 颗双通带条目全部保留。 |
| [gravity_s2](gravity_s2.csv) | 1 | [GRAVITY，arXiv:1904.05721，第 1 页摘要](https://arxiv.org/pdf/1904.05721#page=1)。S2 轨道拟合给出 8178 pc，统计误差 13 pc、系统误差 22 pc，三列保留原单位和精度。 |
| [mwgc.dat](mwgc.dat) 中的 NGC 5466 | 1 | Harris 2010 年 12 月版第 I 部分，核对标识符及末三列日心 X、Y、Z 为 3.3、3.0、15.3 kpc。保留原表正负号及小数位，俯视与侧视读取同一行。 |
| [lab_plane](lab_plane.csv) | 121 × 11 | [Köppen 的 LAB 1° 数据立方体](https://portia.astrophysik.uni-kiel.de/~koeppen/JS/data/lab1deg.fit)，SHA-256 为 `174de71ce1fe89442e8ea2df69bd326a320fd03658145156c7c22d65d8ab2951`。首块 2880 字节，三轴为银经、银纬、LSR 速度，长度 73、61、351。按发布程序 CRPIX 均为 0，起点 −180°、−30°、−350000 m/s，步长 5°、1°、2000 m/s。用大端有符号 16 位数另读全数组，与零起点切片 `[135:256, 30, 40:51]` 逐格核对全部 1331 个整数。无 31000 或亮温距 −1 K 小于 0.01 K 的缺测标记。银经 30° 的 +22、+110、+120 km/s 谱道原值为 15645、−13903、−26182，按 BZERO = 70、BSCALE = 0.0025 换得 109.1125、35.2425、4.545 K。 |
| [galaxy_model](galaxy_model.csv) | 1 | [McClure-Griffiths 与 Dickey 图 5 及拟合式](https://arxiv.org/pdf/1608.03683#page=11)，核太阳半径和速率 8.5 kpc、220 km/s，归一化直线斜率 0.171、截距 0.889。 |
| [coma](coma.csv) | 8 | [Zwicky 1933 德文原刊第 119 页](https://ned.ipac.caltech.edu/level5/March17/Zwicky/paper.pdf#page=10)第 3 节，先左栏 8500、7900、7600、7000，再右栏 6000、6700、6600、5100 km/s。末项带问号，保留原值并单列标志。 |
| [abell1689](abell1689.csv) | 1 | [Coe 等摘要及正文](https://arxiv.org/pdf/1005.0398)核星系团红移 0.187、参照源红移 2 及相应的等效 Einstein 半径 47.0 ± 1.2″。 |
| [hubble_1929](hubble_1929.csv) | 24 | [Hubble，PNAS 15，第 169 页表 1](https://www.hep.shef.ac.uk/cartwright/phy306/papers/hubble1929.pdf#page=2)按对象核 r、v，补两麦哲伦云和 22 个 NGC 编号。负速度对应 NGC 6822、598、221、224、3031。末四行均为 2.0 Mpc，按正文标记 Virgo。 |
| [sn1997ex](sn1997ex.csv) | 3 | [Blondin 等表 2](https://arxiv.org/pdf/0804.3595#page=6)，815.08、839.96、846.03 三历元，取经过时间、光谱年龄及其误差。初相位为 −1.6 日，未把相对年龄差当作年龄。 |
| [aging](aging.csv) | 13 | [Blondin 等表 3](https://arxiv.org/pdf/0804.3595#page=8)，1996bj 至 2007un，按编号逐一核 z、实测变化率和标准误差。原表另列预期变化率。 |
| [sn1996j](sn1996j.csv) | 12 | [Riess 等表 4](https://arxiv.org/pdf/astro-ph/9805201#page=68)的 1996J 段，逐次核日期、B、V 和误差。135.6 三次、157.6 两次均保留。127.6 缺 V，161.8、168.7 缺 B。 |
| [near](near.csv) | 27 | [Riess 等表 10](https://arxiv.org/pdf/astro-ph/9805201#page=72)，1992bo 至 1993ag，按 SN 核 log cz 和左组 MLCS 距离模数，补齐括号内的误差。讲义的等权零点计算不变。 |
| [far](far.csv) | 10 | [Riess 等表 5](https://arxiv.org/pdf/astro-ph/9805201#page=70)，1996E 至 1995K，核编号、z、MLCS 距离模数及误差。1997ck 保留在图中，按分类不确定性从均值中排除。 |
| [planck](planck.csv) | 1 | [Planck 2018 VI 表 2](https://arxiv.org/pdf/1807.06209#page=16)，TT,TE,EE+lowE+lensing 同一栏。H₀ 除以 100 得 h，另核 Ωₘ、Ωᵦh² 和拖曳时声视界。 |
| [desi](desi.csv) | 5 | [DESI 2024 VI 表 1](https://arxiv.org/pdf/2404.03002#page=13)，依次为 LRG1、LRG2、LRG3+ELG1、ELG2、Lyα QSO。核有效红移、两方向距离比及各自误差。补录示踪样本和两距离比的相关系数。仅取各向异性测量，未用相关系数拟合。 |

[ben]: https://arxiv.org/pdf/astro-ph/0612465

### 恒星光谱与双星计时

- [Pickles Atlas](https://www.stsci.edu/hst/instrumentation/reference-data-for-calibration-and-tools/astronomical-catalogs/pickles-atlas.html) 的 UVKLIB 文件序号和光谱型对照表。核对 O5 V、B3 V、A0 V、F5 V、G2 V、K5 V、M2 V 七列，FITS 二进制表列为 WAVELENGTH (angstroms)、FLUX (flam)，均为 1E。原表每列 4771 点，截取的 301 行全部保留，无空缺。对照 Hβ 附近 486.0 nm 的模板归一化读数，B3 V、A0 V、F5 V 依次约为 0.65、0.50、0.77。
- [Weisberg、Nice 和 Taylor，arXiv:1011.0718，PDF 第 14 页图 2](https://arxiv.org/pdf/1011.0718#page=14)，SHA-256 为 be849c6ab4b9076c1c37628b6b30ad1c86b203362c4550692d2fbf5fe13a66ab。按黑色实心点的中心和对应误差棒的矢量路径提取 27 组坐标，保留重叠点。横轴 113.76、488.88 对应 1975、2005 年，纵轴 522.96、79.92 对应 0、−45 s。图元有约 0.24 单位的量化间隔，相当于约 0.02 年、0.024 s。末点为约 2006.6 年、−43.6 s。若误差棒两端在图中重合，只表示图上无法分辨。未据此反推计时精度，未将图点用于正文的参数拟合。

## 附录天象复原和观测资料

2026 年 12 月 29 日核查。星图、星表和月面各自的逐项记录另见[全天星图](atlas_notes.md)、[星官与亮星](asterisms_notes.md)、[月面与太阳系](moon_atlas_notes.md)。
下列古籍按链接的电子文本核对卷次和原句。排印时统一简体字和标点，未据各版本的原刻作校勘。

### 岁差、暮光和出没

- [《毛诗正义》卷八](https://zh.wikisource.org/wiki/毛詩正義/卷八)，豳风《七月》首章首句及其下毛传。诗句和“大火”“流，下也”的解说分别标明。从夏至到秋分按太阳黄经取样，不把诗中月份对应到现代某一天。北纬 35°，太阳中心在西方降至 −6°，公元前 1000 年用天文年号 −999。以心宿二 HR 6134 为标志，太阳黄经 90°、180° 时算得高度约 40.1°、5.0°。
- [杜甫《赠卫八处士》](https://zh.wikisource.org/wiki/贈衛八處士)开头两联和[《左传》昭公元年](https://zh.wikisource.org/wiki/春秋左氏傳/昭公)子产答叔向段。以参宿二 HR 1903 和心宿二 HR 6134 代表两个星群，取公元 760 年附近的平均星位。图 D.2 上图取北纬 20° 心宿二升至 5° 的时刻（当地恒星时约 10 时 14 分），据同一时刻的两星时角标出星位，画出心宿二的高度、赤纬、时角绝对值和测站纬度。天轴与赤道面内的子午线半径正交，直角符号与两条边按同一视角投影。
  - 下图覆盖南纬 90° 至北纬 90°，从当地恒星时 22 时到次日 22 时，计算时按 −2 至 22 时连续作图。色带表示几何高度，未扣除白昼。恒星高度为 h 时，天顶与恒星的角距为 90° − h。天顶的赤经为当地恒星时，赤纬为地理纬度。高度从 0° 至 85°，每隔 5° 取一条等高度线。两星的 0° 等高度线及心宿二的 5° 至 20° 等高度线围住南天极，逐时解出纬度，沿图框南边闭合。其余各线绕恒星描出闭合小圆。将时间换为角度，按弧中点到弦的距离加密采样，阈值为 0.025°。先画蓝色的参宿二，再画红色的心宿二，两层半透明色带叠加。
  - 对高度 0° 和 5°，用二分法求心宿二升至该高度时参宿二恰好降至此高度的北纬，分别为 35.719° 和 17.644°。两星同时在地平线上时，对跖点也满足同一条件，两地纬度反号，当地恒星时相差 12 时。图中标注取整到恒星分和 0.1°，交点先按未圆整值加入两条边界。由下中天高度为零求得心宿二、参宿二终日不落的临界南纬分别为 67.221°、87.154°。
  - 用恒星与天顶的角距逐点核对等高度线，另检验折线各段中点。北纬 20°、35° 处的重叠时长先求差再圆整至恒星分，按恒星分抽样独立核对。南纬 60° 处，参宿二升起至心宿二落下约 128 恒星分，心宿二升起至参宿二落下约 285 恒星分。
- [precession_angles.csv](precession_angles.csv) 共 4 行，依 [ERFA pfw06](https://github.com/liberfa/erfa/blob/master/src/pfw06.c) 的 γ、φ、ψ 和 [obl06](https://github.com/liberfa/erfa/blob/master/src/obl06.c) 的 ε，摘取 IAU 2006 的数值系数。自 J2000.0 起的儒略世纪数为自变量，c0 到 c5 按常数项至五次项排列，角单位为角秒。按先后绕 z、x、z、x 轴主动旋转 −γ、−φ、ψ、ε。以[ERFA 检验值](https://github.com/liberfa/erfa/blob/master/src/t_erfa_c.c#L5848-L5866)的 JD 2450124.4999 矩阵第一行和三个不同方向的星位复核。这里仅据公开数值独立计算，没有引入 ERFA 程序。
- 以上两图把 V/50 的 J2000.0 方向近似作固定惯性方向。太阳在平均黄道上，不计章动、光行差、自行、折射和消光。长期外推仅用于教学，地平附近几分钟的差值尤其受折射与山岭影响。

### 贞观十七年和至和元年

- [《新唐书》卷三十三《天文志三》](https://zh.wikisource.org/wiki/新唐書/卷033)，荧惑条贞观十七年，取二月“犯键闭”至三月癸酉“逆行犯钩钤”。[《旧唐书》卷三](https://zh.wikisource.org/wiki/舊唐書/卷3)另有“十九日而退”，本图只标《新唐书》有干支的两晚。术语对照[《文献通考》卷二百八十](https://zh.wikisource.org/wiki/文獻通考_(四庫全書本)/卷280)“按五星之变”段，未将“守”折作一个精确的留日。
- [历日对照](https://ctext.org/date.pl?entityid=133295&if=gb&month=3&remap=gb&year=g40)三月初七丁巳和二十三癸酉，对应儒略历 643 年 4 月 1、17 日。按儒略历独立换算，两日正午的 JDN 为 1956004、1956020。以甲子为 0，(JDN + 49) mod 60 得 53、9。
- [mars_643.csv](mars_643.csv) 共 57 行，据 NASA/JPL Horizons API 1.2 的 DE441 地心观测者表，地球中心 500@399 到火星系质心 4。每日 16 时 UT1，混合日历的儒略历段，首末日期 0643-03-08 和 0643-05-03。取第 1 项天体测量赤经赤纬，ICRF，度，保留原列 9 位小数。原表所用 UT 在 1962 年以前为 UT1。相邻日位置以线段连接。按[查询与比对方法](README.md#复核火星星历和深空天体原表)逐行比对原下载。
- 星图同取 J2000.0 方向，黄赤交角取 23.4393°。逐日样点的黄经在 3 月 26 日最大，未内插准确留时。4 月 1 日赤经 245.087367833°、赤纬 −20.585939165°，距心宿一 HR 6084 约 5.0°。4 月 17 日赤经 241.996567894°、赤纬 −20.697100904°，距钩钤两星 HR 5993、5997 分别约 0.3°、0.2°。球面余弦公式独立核对角距。图中所用的时刻、地心视点和忽略恒星自行均为现代复算的约定。
- [《宋史》卷十二《仁宗本纪四》](https://zh.wikisource.org/wiki/宋史/卷012)取嘉祐元年辛未司天监言，回述至和元年五月。[卷五十六《天文志九》](https://zh.wikisource.org/wiki/宋史/卷056)在至和元年五月己丑条记“东南”，照录。将 M1 中心与天关 HR 1910 在今天的星图上比较，赤经较小、赤纬较大，球面角距 1.14°。关于方位相反的问题参见 [Stephenson 与 Green，ASP Conference Series 342，第 68 页](https://www.aspbooks.org/publications/342/063.pdf#page=6)。今图不代表一次现代测定的爆发位置。

### 深空天体与换算

- [messier.csv](messier.csv) 共 16 行，按本卷寻星图、星官、物理实例和不同视直径选择。取 McArthur、Frommert、Kronberg 的 [SEDS Messier Object Data](https://messier.lamost.org/seds/seds.org/messier/en/data1.html)，2007 年 8 月 22 日版。M 号作键，NGC、Con、Type、ra、dec、B、D 逐字段与原表比对。M45 的 NGC 栏沿用横线，J2000.0 赤经为时与十进制分，赤纬为带符号度与角分。B 按表头说明指目视星等，D 指角分。原表的 Type 编码保留，M82 仅标“星系”。中文名采用通行译名或星座与 M 号。仅节录观测参数，不转录整份目录或天体说明。
- 距离另取 [NASA Hubble Messier Catalog](https://science.nasa.gov/mission/hubble/science/explore-the-night-sky/hubble-messier-catalog/) 同号条目的 Distance 约数，M7 取 [ESO 1406](https://www.eso.org/public/news/eso1406/) 的 800 光年，统一为千光年。M1、M45 分别采用 6.5 和 0.445，SEDS 旧表末列为 6.3 和 0.38。正文估计距离与角大小时保留所用原资料各自的精度。M81 和 M82 的中心间距约 37 角分，分别加上两者的长半轴后约 52 角分。M13 和 M51 按表列角径及距离计算投影大小，先用未圆整的两值取比，最后以两位有效数字列出三项结果。四幅照片的多波段合成、发布者和许可见[观测图像说明](../figures/observations/README.md)。
- 常数表在 SI 中以真空光速、Planck 常数和 Boltzmann 常数计算 Stefan–Boltzmann 常数。轨道、引力长度使用 JPL 的太阳引力参数，质量以 G 换算。标称半径、光度和有效温度分别取 IAU 2015 B3 定义。儒略年为 365.25 个 86400 秒的日，横向速度系数由每年一天文单位换算至千米每秒。星等差采用同通带、同零点。
