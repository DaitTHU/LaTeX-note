function export_micrometre_plot(filename, labels, background)
% MATLAB's LaTeX interpreter only has italic \mu. Let siunitx typeset the
% affected labels at their MATLAB positions, keeping the whole PDF vector.
fig = ancestor(labels(1), "figure");
axs = findall(fig, Type="axes");
axesUnits = get(axs, {'Units'});
labelStyle = get(labels, {'Units', 'Color'});
restoreAxes = onCleanup(@() set(axs, {'Units'}, axesUnits));
restoreLabels = onCleanup(@() set(labels, {'Units', 'Color'}, labelStyle));
set(axs, Units="points")
set(labels, Units="points")
drawnow

% With figure padding, the PDF and the axes share an origin in PDF points.
% Crop to the axes and their ticks and labels, including all tiles.
lo = [Inf Inf];
hi = [-Inf -Inf];
for ax = axs(:)'
    p = ax.Position;
    inset = ax.TightInset;
    lo = min(lo, p(1:2) - inset(1:2));
    hi = max(hi, p(1:2) + p(3:4) + inset(3:4));
end
source = [
    "\documentclass[tikz,border=1bp]{standalone}"
    "\usepackage{lmodern,siunitx}"
    "\begin{document}"
    "\begin{tikzpicture}[x=1bp,y=1bp,inner sep=0pt,outer sep=0pt]"
    "\clip (" + join(string(lo), ",") + ") rectangle (" + join(string(hi), ",") + ");"
    "\node[anchor=south west] at (0,0) {\includegraphics{plot.pdf}};"
];
for label = labels(:)'
    box = label.Extent;
    centre = label.Parent.Position(1:2) + box(1:2) + box(3:4)/2;
    formula = replace(string(label.String), "\mu\mathrm{m}", "\unit{\micro\metre}");
    source(end+1) = "\definecolor{ink}{rgb}{" + join(string(label.Color), ",") + "}";
    source(end+1) = "\node[ink,rotate=" + label.Rotation + ",font=\fontsize{" + ...
        label.FontSize + "bp}{" + 1.2*label.FontSize + "bp}\selectfont] at (" + ...
        join(string(centre), ",") + ") {" + formula + "};";
end

work = tempname;
mkdir(work)
clean = onCleanup(@() rmdir(work, 's'));
% Hiding the labels with Visible="off" would reflow the axes.
set(labels, Color="none")
exportgraphics(fig, fullfile(work, "plot.pdf"), ContentType="vector", ...
    Padding="figure", BackgroundColor=background)
writelines([source; "\end{tikzpicture}"; "\end{document}"], fullfile(work, "labels.tex"))
typeset(work)
movefile(fullfile(work, "labels.pdf"), filename)
end

function typeset(work)
previous = cd(work);
restore = onCleanup(@() cd(previous));
command = "xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error labels.tex";
if isunix && ~ismac
    % Let Linux XeLaTeX use the system libstdc++ instead of MATLAB's bundled copy.
    command = "env -u LD_LIBRARY_PATH " + command;
end
[status, log] = system(command);
if status ~= 0 || contains(log, "Missing character:")
    error("XeLaTeX could not typeset the axis labels.\n%s", log)
end
end
