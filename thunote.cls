\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{../thunote}[2020/09/08 Tsinghua University Note Template]

\newcommand\thu@error[1]{
  \ClassError{thuthesis}{#1}{}
}

\LoadClass[a4paper, UTF8, openany, oneside]{ctexbook}

% Fandol lacks some technical characters (e.g. exergy/anergy in thermodynamics).
% Keep the platform's main fonts and use Noto only for missing CJK glyphs.
\IfFontExistsTF{Noto Serif CJK SC}{%
  \xeCJKsetup{AutoFallBack=true}
  \setCJKfallbackfamilyfont{\CJKrmdefault}[
    BoldFont={Noto Serif CJK SC Bold},
    ItalicFont={Noto Serif CJK SC},
    BoldItalicFont={Noto Serif CJK SC Bold}
  ]{Noto Serif CJK SC}
}{}

\author{Dait}
\date{}

\RequirePackage[margin=3cm]{geometry}

% \RequirePackage[T1]{fontenc}  % font encoding

\catcode`\。=\active 
\newcommand{。}{．}
\catcode`\（=\active 
\newcommand{（}{(}
\catcode`\）=\active 
\newcommand{）}{)}

\RequirePackage{anyfontsize}

\renewcommand{\contentsname}{目　录}
\renewcommand{\listfigurename}{插　图}
\let\oldlistoffigures\listoffigures
\let\oldnumberline\numberline
\renewcommand{\listoffigures}{%
  \renewcommand{\numberline}{\figurename~\oldnumberline}%
  \oldlistoffigures%
  \renewcommand{\numberline}{\oldnumberline}}
\renewcommand{\listtablename}{表　格}
\let\oldlistoftables\listoftables
\renewcommand{\listoftables}{%
  \renewcommand{\numberline}{\tablename~\oldnumberline}%
  \oldlistoftables%
  \renewcommand{\numberline}{\oldnumberline}}

\newcommand{\preface}{\chapter{前　言}}

\RequirePackage[title]{appendix}

\RequirePackage{amsmath,amssymb,amsthm,mathrsfs,cancel}
\theoremstyle{definition}
\newtheorem*{corollary}{推论}
\newtheorem*{remark}{注}
\newtheorem*{lemma}{引理}
\newenvironment{solution}
  {\par\smallskip\noindent\textbf{解}\quad\ignorespaces}
  {\par}
\everymath{\displaystyle}
% \allowdisplaybreaks[4] % 0: no-break; 4: force-break

\RequirePackage{paralist}
\let\itemize\compactitem
\let\enditemize\endcompactitem
\let\enumerate\compactenum
\let\endenumerate\endcompactenum

\renewcommand{\thempfootnote}{\Roman{mpfootnote}}
\renewcommand{\thefootnote}{\Roman{footnote}}

% Hang the optional-reading mark in the number–title gap, including in the TOC.
\DeclareRobustCommand{\thu@optionalmark}{%
  \texorpdfstring{\llap{\scalebox{.75}{*}\kern.1em}}{* }}
\newcommand{\sectionstar}[1]{\section{\thu@optionalmark#1}}
\newcommand{\subsectionstar}[1]{\subsection{\thu@optionalmark#1}}
\newcommand{\subsubsectionstar}[1]{\subsubsection{\thu@optionalmark#1}}

\RequirePackage{xr-hyper}
\RequirePackage{hyperref}
\hypersetup{
	% pdftitle={\coursename},
	% pdfauthor={\authorname},
	colorlinks=true, breaklinks=true,
	linkcolor=black, citecolor=black, urlcolor=blue
}
% The title page and the main matter both use page 1. Only the latter
% should create a page anchor, otherwise PDF links have duplicate targets.
\AddToHook{cmd/maketitle/before}{\hypersetup{pageanchor=false}}
\AddToHook{cmd/maketitle/after}{\hypersetup{pageanchor=true}}
\renewcommand{\eqref}[1]{(\ref{#1})}
\newcommand{\chapref}[1]{第\ref{#1}章}
\newcommand{\secref}[1]{第 \ref{#1} 节}
\newcommand{\ssecref}[1]{第 \ref{#1} 小节}
\newcommand{\appref}[1]{附录 \ref{#1}}
\newcommand{\dfnref}[1]{定义 \ref{#1}}
\newcommand{\thmref}[1]{定理 \ref{#1}}
\newcommand{\lawref}[1]{定律 \ref{#1}}
\newcommand{\exmref}[1]{例 \ref{#1}}
\newcommand{\figref}[1]{图 \ref{#1}}
\newcommand{\tabref}[1]{表 \ref{#1}}
% \let\oldpageref\pageref
% \renewcommand{\pageref}[1]{第 \oldpageref{#1} 页}
\RequirePackage{refcount}
\newcommand{\pagenumref}[1]{\getpagerefnumber{#1}}

\RequirePackage{float}
\RequirePackage[above]{placeins}
% 中等大小的图表尽量和正文同页，图表合计占满七成版心才单独成页。
\renewcommand{\topfraction}{.8}
\renewcommand{\bottomfraction}{.5}
\renewcommand{\floatpagefraction}{.7}
\setlength{\intextsep}{12pt plus 2pt minus 4pt}
\setlength{\textfloatsep}{18pt plus 3pt minus 5pt}
\RequirePackage{graphicx}
\newcommand{\tikzfigure}[2][]{%
  \IfRefUndefinedExpandable{tikz:#2}{%
    \ClassError{thunote}{Unknown TikZ figure '#2'}%
      {Build figures/tikz.tex first, then check its label and the externaldocument path.}%
  }{%
    \includegraphics[#1,page=\pagenumref{tikz:#2}]{figures/tikz.pdf}%
  }%
}
\RequirePackage[hypcap=false]{caption}
\RequirePackage{subcaption}
\RequirePackage{booktabs}
% An inner minipage must not collect the enclosing tcolorbox's pending notes.
\newinsert\thu@captionfootins
\newcount\thu@captionfootnote
\skip\thu@captionfootins=\skip\@mpfootins
\newenvironment{notecaptionblock}
  {\begin{center}%
   \let\@mpfootins\thu@captionfootins
   \let\c@mpfootnote\thu@captionfootnote
   \begin{minipage}{\linewidth}\centering}
  {\end{minipage}\end{center}}

\RequirePackage{siunitx}[2021/05/17]
\sisetup{
  inter-unit-product = \ensuremath{{}\cdot{}},
  per-mode = power-positive-first,
  range-units = single,
  uncertainty-mode = separate,
  range-phrase = {\,\text{至}\,}
}
\DeclareSIUnit\atm{atm}

\RequirePackage{tcolorbox}
\tcbuselibrary{theorems, skins, breakable, hooks}
\definecolor{MatchaGreen}{HTML}{73C088}
\definecolor{MelancholyBlue}{HTML}{9EAABA}
\definecolor{PureBlue}{HTML}{80A3D0}
\definecolor{PeachRed}{HTML}{EA868F}
\definecolor{LawViolet}{HTML}{806995}
\definecolor{SchembriumYellow}{HTML}{fbd26a}
\tcbset{thu theorem/.style={
  enhanced, breakable, sharp corners,
  % 跨页时避免把段落首行单留在框底，或把引出公式的末行单留在续框开头。
  before upper pre={\clubpenalty=10000\displaywidowpenalty=10000\relax},
  attach boxed title to top left = {yshifttext = -1mm},
  before skip = 2ex,
  % Flush pending floats before measuring the box. On the last page of a
  % split box, prevent later floats from moving above its continuation.
  before pre={\ifinner\else\FloatBarrier\fi},
  extras last={code={\suppressfloats[t]}},
  colback = #1!5,
  colframe = #1,
  fonttitle = \bfseries,
  boxed title style = {sharp corners, size = small, colback = #1},
}}
\newtcbtheorem[number within = section]{example}{例}{thu theorem=MatchaGreen}{exm}
\newcounter{pslt}
\newtcbtheorem[use counter = pslt]{postulate}{假设}{thu theorem=MelancholyBlue}{psl}
\newtcbtheorem[number within = section]{definition}{定义}{thu theorem=PureBlue}{dfn}
\newtcbtheorem[number within = section]{theorem}{定理}{thu theorem=PeachRed}{thm}
\newtcbtheorem[number within = section]{law}{定律}{thu theorem=LawViolet}{law}
\newtcolorbox{model}[1]{thu theorem=MelancholyBlue!65!black,breakable=false,title={模型：#1}}
\newtcbtheorem[number within = section]{method}{方法}{
  thu theorem=SchembriumYellow,
  coltitle = black!85,
}{mtd}


