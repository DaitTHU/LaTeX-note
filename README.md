# LaTeX-note

用 LaTeX 编写的十卷中文数理课程笔记。

> Chinese-language notes on mathematics and physics courses at Tsinghua University, with LaTeX sources and MATLAB figure scripts.

**[下载已发布的笔记 PDF（ZIP）](https://github.com/DaitTHU/LaTeX-note/releases/latest/download/course-notes.zip)**。解压后，每门课程对应一个目录，可离线阅读。旧版本可在[历次发布](https://github.com/DaitTHU/LaTeX-note/releases)中查找。

## 课程目录

| 课程 | LaTeX 入口 | 主要内容 |
| --- | --- | --- |
| 线性代数 | [LA.tex](Linear%20Algebra/LA.tex) | 线性方程组、正交性、特征值、奇异值分解与线性映射 |
| 概率论与数理统计 | [PS.tex](Probability%20and%20Statistics/PS.tex) | 概率分布、极限定理、估计与检验、回归、随机过程与测量不确定度 |
| 数学物理方法 | [MMP.tex](Method%20of%20Mathematics%20and%20Physics/MMP.tex) | 由弦振动与热流建立定解问题，按模态、积分变换和点源响应求解，再以电极几何、电容及近似误差检验方法 |
| 数值分析 | [NA.tex](Numerical%20Analysis/NA.tex) | 方程求解、特征值、插值与逼近、数值积分与常微分方程。部分内容待补 |
| 经典力学 | [CM.tex](Classical%20Mechanics/CM.tex) | 从 Newton 力学、中心力和振动到刚体与 Hamilton 力学，附复习题 |
| 量子力学 | [QM.tex](Quantum%20Mechanics/QM.tex) | 从实验引入量子态与测量，再讨论动力学、角动量、近似方法、光谱、散射与相对论量子力学。附录整理实验读数、近似条件、推导依据及 Clebsch–Gordan 系数 |
| 统计力学 | [SM.tex](Statistical%20Mechanics/SM.tex) | 热力学与临界现象、系综与 Ising 链、量子气体和 Fermi 液体、输运与线性响应、有限温度 Green 函数 |
| 电动力学 | [ED.tex](Electrodynamics/ED.tex) | 电磁场与边值问题、波导与辐射、Mie 散射、腔模量子化与自发发射、Casimir 力及相对论量子电动力学 |
| 核辐射物理及探测学 | [NRD.tex](Nuclear%20Radiation%20and%20Detection/NRD.tex) | 上篇讲核结构、衰变、核反应与辐射相互作用，下篇讲气体、闪烁、半导体探测器的信号形成以及计数统计、能谱测量与中子探测 |
| 天文学 | [AST.tex](Astronomy/AST.tex) | 天体的视运动与几何测距、行星与天体力学、恒星物理、广义相对论、星系动力学和相对论宇宙学，见[全卷大纲](Astronomy/outline.md) |

使用旧版笔记时，可查阅[勘误](docs/errata.md)。各卷独立图册可在对应提交的 [GitHub Actions 构建](https://github.com/DaitTHU/LaTeX-note/actions/workflows/latex.yml)中下载 `supplements`（需登录 GitHub）。

## 从源码编译

在仓库根目录运行 `make` 查看课程缩写和命令。编译需要 Python 3.9 或更高版本、XeLaTeX 和 latexmk。Ubuntu 的 TeX Live 包和中文字体清单见[构建工作流](.github/workflows/latex.yml)。

```sh
make ast             # 复算并校验天文学数据，编译图册和正文
make qm sm           # 分别编译量子力学和统计力学
make all             # 编译十卷
make archive         # 编译十卷并打包为 course-notes.zip
```

经典力学和天文学无需 MATLAB。天文学所需的[数据](Astronomy/data/README.md)与[照片](Astronomy/figures/observations/README.md)随卷保存。其余八卷直接运行对应的编译命令即可，例如 `make qm`。首次构建会用基础 MATLAB R2025b 生成插图。以后只重跑输入变化、输出缺失或输出被修改的绘图脚本。只改正文时通常无需启动 MATLAB。用 `make qm-matlab-plan` 可预览将重画的图和原因。

每卷先编译 TikZ 图册，再编译正文，PDF 和 SyncTeX 写在各自的主文件旁。正文编译完成后会[自动检查排版](CONTRIBUTING.md#编译与排版检查)，提示大片留白、孤立标题、行内公式撑高行距、括号尺寸和数学间距问题。单独编译图册可用 `make qm-atlas`。没有 GNU Make 时可直接使用[构建脚本](scripts/build_notes.py)。

首次编译或改动图册、绘图脚本、数据后，先在仓库根目录运行该卷的 Make 命令（如 `make qm`）。只改正文时，在 VS Code 打开仓库根目录，选中课程主文件，点击 LaTeX Workshop 的绿色三角即可用 XeLaTeX 编译。打开扩展内置 PDF 预览，在正文上按住 ⌘ 点击即可跳回对应源码。从源码按 ⌘⌥J 可定位到 PDF。

单位圆盘到上半平面的共形映射图收在数学物理方法图册中，与该卷正文一起用 `make mmp` 编译。

GitHub Actions 与本地使用同一份绘图清单和 `make archive` 打包命令。云端另缓存 MATLAB 插图、TikZ 图册和各卷正文。全部插图通过校验时会跳过 MATLAB 安装与绘图。

## 勘误与贡献

欢迎通过 Issue 或 Pull Request 提交勘误。请注明课程、章节和公式或源文件位置，并附推导、反例或参考出处。绘图约定、数据来源和构建排查见[贡献指南](CONTRIBUTING.md)。跨卷共用记号、行内分式与多行公式编号见[数学宏与公式排版](mathdef_example.md)。

笔记整理自课程讲义及教材。[共享排版类](thunote.cls)主要参考 [ThuThesis](https://github.com/tuna/thuthesis)。项目自有代码与文档采用 [GPL-3.0 许可证](LICENSE)。第三方图例、照片与数据保留各自的署名和许可条件。
