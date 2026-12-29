# 贡献指南

欢迎公式勘误、推导补全、例题和排版改进。请尽量一次处理一个明确问题，保留作者原有符号约定和章节结构。

## 提交物理或数学勘误

请说明：

1. 课程、章节及源文件位置，原式或原论断是什么。
2. 修正后的表达式，以及使用的单位制、符号约定和适用条件。
3. 验证依据：简短推导、量纲检查、守恒律、极限情形或独立计算。若查阅资料，注明作者、书名、版本和页码，或给出公开讲义的稳定链接。

避免只替换结论而保留错误的中间步骤。对复振幅明确时间约定，对量子态明确归一化和边界条件，对统计结果区分模型假设、近似和实测结论。尚未确认的问题可以先在 Issue 中讨论，不必改成确定结论。

## 编译与排版检查

在仓库根目录运行 GNU Make。各卷缩写取自 [build_notes.py](scripts/build_notes.py) 的 `NOTES`，Make 目标用小写。运行 `make help` 可列出当前课程及需要 MATLAB 插图的卷。各卷编译时会自动检查并按需生成 [MATLAB 插图](#matlab-绘图)。Ubuntu 的 TeX Live 包和中文字体清单见[构建工作流](.github/workflows/latex.yml)。

| 操作 | 选定课程 | 全部课程 |
| --- | --- | --- |
| 预览待重画脚本和原因 | `make qm-matlab-plan` | `make matlab-plan` |
| 强制重画 MATLAB 插图 | `make qm-matlab` | `make matlab` |
| 只编译 TikZ 图册 | `make qm-atlas` | `make atlas` |
| 先编译图册，再编译正文 | `make qm` 或 `make qm sm ed` | `make all` |

修改共享模板或数学宏后运行 `make all`。执行 `make archive` 会编译全部课程并将正文 PDF 打包为 `course-notes.zip`，可用 `ARCHIVE=文件名.zip` 改写输出路径。
包含天文学图册的构建会先运行该卷的复算、生成物校验和测试，详见[天文学数据说明](Astronomy/data/README.md)。可以用 `PYTHON` 指定解释器。

未安装 Make 时，可用 `python3 scripts/build_notes.py QM SM ED` 编译选定课程，省略课程缩写则编译全部。加 `--atlas-only` 只编译图册，加 `--archive course-notes.zip` 可在编译后打包。直接调用脚本会使用天文学卷现有的生成物。

GitHub Actions 使用同一套 `make matlab-plan` 和 `make archive` 规则。云端通过 `MATLAB_CACHE` 指定独立的插图缓存，通过 `MATLAB_STAGE` 指定本次运行的新目录。规划时只为待更新的脚本准备输入和 `run_pending.m`，由 MathWorks 官方动作启动 MATLAB。打包时复查这批输入和全部预期输出。没有待更新项时跳过安装和绘图。普通本地构建无需设置这两个变量。

CI 通过 `TEX_CACHE` 指定 TeX 缓存目录。各入口根据上次编译实际读取的文件逐项核对内容，图册和正文分别恢复同次生成的 PDF、SyncTeX 和带页码的 `.aux`。新增、删除或改名构建输入时，CI 重新建立 TeX 缓存，以识别首次出现的可选输入。

编译失败时，查看出错入口旁的 `*.build.log` 获取完整命令输出，或查看 `*.log` 定位 TeX 报错。出现 `Unknown TikZ figure` 时，核对正文引用与图册中的标签，再用构建脚本按顺序重编图册和正文。Linux 上如提示缺少“㶲”等专业汉字，检查是否安装了 `fonts-noto-cjk`。

每次构建正文时，[排版检查](scripts/check_layout.py)都会读取同次编译的 SyncTeX 和 `.aux`，包括本地无需重编和 CI 命中缓存的情况。提示不阻断编译和打包。终端列出源文件、行、列、印刷页和 PDF 页，GitHub Actions 将提示标在相应源码行。以下是检查旧版天文学卷时的输出。

```text
Astronomy/chapters/earth.tex:218:1: warning: AST 第 75 页（PDF 第 84 页），连续留白约占版心高度的 37%，请检查 \FloatBarrier
```

- 正文版心中连续空白达到高度的 30% 时提示。按排版盒估计图文占用，排除页眉页脚、前置页、分篇扉页和章末自然留白。优先定位到触发分页的命令，其次给出空白边缘的源码行。
- 节、小节等标题独自落在页末时提示。单独一行的 `\paragraph` 后紧接定理、定义、例题等框时，也会提示补上引句或省去重复的标题。
- 行内公式按实际行距检查。以本卷正文中最常见的基线间距为参照，比较同页、同宽、左端对齐的相邻行。间距增加至少 10%、行盒之间恰好只剩模板的 `\lineskip`（1 pt），并能定位到较高的行内公式时，列出实测值和常规值。单独成行的文字没有可比的相邻行时不作判断。
- [定界符检查](scripts/math_delimiters.py)按公式结构估计尺寸。普通括号或小一档的括号包住展示样式的分式、积分、带限求和等高结构，左右大小命令不一致，或大号括号只包住单个简单符号时，提示核对。检查会区分脚标、局部数学样式和自动定界符，也识别 `\abs`、`\eval`、`\mel` 等共享宏。最终尺寸请结合嵌套关系和 PDF 判断。
- [源码检查](scripts/tex_spacing.py)检查本卷实际载入的手写 TeX。除括注后紧接 `$...$` 或 `\(...\)` 外，还提示正文公式中的 `\!` 及 `\d`、`\e`、`\vd`、`\uvec`、`\exp`、`\tr` 前重复的 `\,`，包括源码跨行处。同一行跨页且无法区分时列出候选页，缺少映射时说明页码未定位。

打开生成的 PDF，检查提示页、修改页及相邻页的公式换行、行内公式的行距、子式编号与引用，以及图表和页眉。行内分式、行间公式编号和数学源码空格的约定见[数学宏与公式排版](mathdef_example.md)。遇到 `tcolorbox` 跨页警告时，着重检查框内文字与公式是否完整。提交源文件即可，课程 PDF、TikZ 图册和 MATLAB 插图由 CI 生成。

## 插图

同一课程的 TikZ 图片汇集在 `figures/tikz.tex`。简单示意图可以直接写在图册里，例如在量子力学图册中加入一页：

```tex
\begin{tikzpicture}
  \label{spin-axis}
  \draw[->] (0,0) -- (0,1) node[above] {$z$};
\end{tikzpicture}
```

课程入口用 `\externaldocument[tikz:]{figures/tikz}` 读入页码。章节里用稳定的名称选图，`\tikzfigure` 的可选参数与 `\includegraphics` 相同：

```tex
\begin{figure}[htbp]
  \centering
  \tikzfigure[width=.3\linewidth]{spin-axis}
  \caption{自旋测量的量子化轴}\label{fig:spin-axis}
\end{figure}
```

图册里的 `spin-axis` 决定导入哪一页，章节里的 `fig:spin-axis` 用于引用正文图号。移动或增加图页后运行课程构建命令即可更新两者。图源含有作者、出处和许可说明时，请在对应图组旁保留。

需要单独使用的复杂图可以各写成一个 `standalone` 文档。图册加载 `standalone` 宏包，用 `\input{periodic-table.tex}` 读入同一份图源，并在图册导言区加载该图用到的 TikZ 库。要单独导出元素周期表，可从仓库根目录运行以下命令，生成的单页 PDF 就在图源旁边。

```sh
latexmk -cd -xelatex "Nuclear Radiation and Detection/figures/periodic-table.tex"
```

### 实验光路图

讲义用实线表示平面镜的反射面，短斜线贴在镜背，反射光束所在的一侧留白。干涉仪中的分束面用粗虚线，保留反射和透射两路，并在图内或题注标明分束器。探测器可画成带名称的方框，信号线从方框接到计数或读出装置。讲解器件内部过程时，再画出参与该过程的部件。

### 让图表和题注同页

把图与 `\caption` 一起放进 `figure`，把表与 `\caption` 一起放进 `table`。浮动体的源码放在首次讲解处附近，通常用 `[htbp]`。图表在本页放不下时，后文可以接着排。避免为当前页加 `\FloatBarrier`、`\newpage` 或固定预留若干行，正文增删后容易留下大片空白。

模板会在例题、定义、定理等框前排完前文的浮动图表，并为跨页的续框保留页首。长框沿用默认的跨页设置。修改后检查图表顺序、题注和跨页处的上下文。

在例题框内或需要原位排版时，用模板提供的 `notecaptionblock`。它用当前行宽的 `minipage` 包住整组内容，页底空间不足时整组移到下一页。块内的脚注随图表排，块外的脚注仍归外层正文或例题框。跨页例题中，读公式时就要用的记号宜在公式旁说明，免得读者翻到框末查脚注。

```tex
\begin{notecaptionblock}
  \tikzfigure[width=.3\linewidth]{spin-axis}
  \captionof{figure}{自旋测量的量子化轴}\label{fig:spin-axis}
\end{notecaptionblock}
```

原位短表同样放在一个 `notecaptionblock` 内，先写 `\captionof{table}{表题}\label{...}`，再写 `tabular`。跨页长表使用 `longtable`，把表题和首段表头放在 `\endfirsthead` 之前，并用 `\endhead` 指定续页表头。

### 坐标轴和色标

对有量纲且带数值刻度的坐标轴，MATLAB 和 TikZ 都用“量符号 / 单位符号”。例如，`t/s` 轴的刻度 2 表示 2 秒。量符号用斜体，单位符号用正体；复合单位用括号括起，例如 $v/(\mathrm{m}\,\mathrm{s}^{-1})$。色条遵循同一写法。前缀应与送入绘图函数的数值一致，例如将以米记录的波长乘以 $10^9$ 后，轴标写作 $\lambda/\mathrm{nm}$。[BIPM《国际单位制手册》§5.4.1](https://www.bipm.org/en/publications/si-brochure)；[NIST SP 811 §7.1](https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-7-rules-and-style-conventions-expressing-values)

归一化的量直接标出比值，例如 $t/\tau$；概率、量子数和核子计数直接写 $P$、$n$、$Z$。度和弧度用于数值角度轴时标明所选角单位。仅示意方向的坐标箭头可以只标符号。

微米的前缀 μ 和单位 m 都用正体。TikZ 图中可写 `$\lambda/\unit{\micro\metre}$`。MATLAB 内置的 LaTeX 解释器把 `\mu` 排成斜体。两幅黑体谱图和水色散图保留 LaTeX 预览，导出时用 [export_micrometre_plot](figures/matlab/export_micrometre_plot.m) 按轴标的位置、字号和颜色调用 XeLaTeX，把指定轴标中的 `\mu\mathrm{m}` 交给 `siunitx` 排版。

重画这三幅图前，可在 MATLAB 中运行 `system("xelatex --version")` 检查 XeLaTeX。Linux 上请用 `system("env -u LD_LIBRARY_PATH xelatex --version")`。绘图函数只在启动 XeLaTeX 的子进程中移除 `LD_LIBRARY_PATH`，以免系统的 XeLaTeX 加载 MATLAB 自带的旧版 `libstdc++`。

### MATLAB 绘图

在仓库根目录运行 `make qm` 即可完成量子力学插图的增量更新和编译。默认使用 PATH 中的 MATLAB，macOS 上若找不到命令，会尝试默认安装位置的 R2025b。可用 `make qm MATLAB=/Applications/MATLAB_R2025b.app/bin/matlab` 显式指定路径。

[绘图清单](figures/matlab/figures.csv)每行对应一次脚本调用。新增脚本时填写课程目录、脚本名（不含扩展名）、全部输出文件名和额外输入。多项用 `|` 分隔。输出位于该卷 `figures/`，额外输入相对于该卷 `figures/matlab/`。例如 `Runge` 一次生成 `Runge.pdf|Rungeless.pdf`，任何一张过期都会重跑这一个脚本。

构建程序按名称递归查找课程及共用目录中的 MATLAB 辅助函数。字符串中出现的函数名也可能计入。数据文件和动态拼接的函数名无法由此可靠识别，需在清单的 `inputs` 列显式列出文件。每卷 `figures/.matlab.json` 保存各脚本的输入和输出摘要。首次使用或记录丢失时重画一次。只改文件时间不会触发重画。更换本机 MATLAB 版本或字体后，可用 `make qm-matlab` 或 `make matlab` 强制刷新。

构建在独立目录中绘图，脚本失败或未生成全部预期文件时保留原图。日志 `matlab.build.log` 记录 MATLAB 输出和报错栈，终端会列出涉及的课程、脚本和目标文件。CI 出错时可从 `latex-logs` 下载日志。修改构建规则后用 `make build-check` 运行增量构建测试。

调试时也可以直接调用 MATLAB。

```sh
matlab -batch "addpath('figures/matlab'); build_figures"
```

只改一门课的插图时，可以运行 `build_figures("Quantum Mechanics")` 重画这一卷。修改单幅图时，也可以在 MATLAB 中单独运行对应脚本。例如：

```matlab
addpath('figures/matlab')
run('Quantum Mechanics/figures/matlab/free_packet.m')
```

`run` 在脚本所在目录执行，图稿写回该卷的 `figures/`，会覆盖对应的 PDF 或 PNG。直接运行 MATLAB 不会更新摘要，下次 Make 构建仍会核对输出。课程目录和各卷 `figures/` 下生成的 PDF 已加入 `.gitignore`。

这些脚本在基础 MATLAB R2025b 上运行。分布曲线直接计算概率质量或密度，自助抽样用 `randi` 生成有放回的抽样索引，Fermi 积分用 `integral` 计算。

导出带图例的矢量 PDF 时，用 `pad_legend(legend(...))` 给文字右侧留白。已有图例句柄也可以直接传给 `pad_legend(lgd)`。LaTeX 图例使用 `\hspace{0.6em}`，其他图例使用两个不换行空格。普通行尾空格在导出时会被 MATLAB 裁掉。

电动力学、线性代数和核辐射卷的绘图输入保存在各卷的 `figures/matlab/inputs/` 中。

- `water_dispersion.m` 读取 `water_hale_querry_1973.csv` 中 25 °C 液态水的 108 组光学常数。三列依次为真空波长（µm）、折射率实部和消光系数。数据取自原论文表 I 在 0.35–10 µm 范围内的表值，电子转录采用 CC0 许可。图中的强度吸收系数由波长和消光系数换算。[Hale 与 Querry 原论文](https://doi.org/10.1364/AO.12.000555) · [电子数据与许可](https://refractiveindex.info/?shelf=main&book=H2O&page=Hale)
- `svcompress.m` 对 `Original_Doge_meme.jpg` 的灰度矩阵作奇异值分解，比较不同截断秩的近似。摄影者为佐藤敦子（Atsuko Sato）。来源页将原照片列为受著作权保护的非自由内容。[照片来源与权利说明](https://en.wiktionary.org/wiki/File:Original_Doge_meme.jpg)
- `binding_energy.m` 使用 NuDat 导出的 `nndc_nudat_data_export.csv` 和元素符号表 `symbol.mat`。CSV 中的 `z`、`n` 分别是质子数和中子数，`bindingEnergy(keV)` 是以 keV 表示的每核子结合能。[NNDC NuDat](https://www.nndc.bnl.gov/nudat3/)
- `halflife.m` 使用 `halfLife.mat` 中的矩阵 `halfLife(N,Z)`，单位为秒。无穷大表示稳定核素，NaN 表示缺少数据。
- `decay_system.m` 用 `decay_series.csv` 依次绘制钍系、铀系和锕铀系。边表取自作者的 Radiation 项目，保留原图中母核、子核、跃迁强度和半衰期的对应关系。原程序把相同质子数与中子数的核态合并到同一节点，`parentState` 标记产生该条边记录的母核态。[Radiation 的衰变链计算](https://github.com/DaitTHU/Radiation/blob/2629d2662865b396c23c6d0524886d3f662dd487/%40Nuclide/decayChain.m)

核壳层模型的自旋–轨道分裂图由 `figures/tikz.tex` 中的 `spin-orbit-splitting` 图页生成。

绘图脚本和共用辅助函数采用仓库的 [GPL-3.0 许可](LICENSE)。引入其他作者的代码、照片或数据时，请在相应文件或说明中保留来源和许可。
