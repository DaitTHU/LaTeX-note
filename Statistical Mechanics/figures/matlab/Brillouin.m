[ax, guide] = sm_plot_axes();
j = [1/2 1 2]';
a = linspace(0, 5, 1000);
B = zeros(numel(j), numel(a));
B(:, 2:end) = ((j + 1/2).*coth((j + 1/2).*a(2:end)) - coth(a(2:end)/2)/2)./j;
curves = lincomp(plot(ax, a, B));

% B_j(a) approaches (j + 1)a/3 in a weak field.
weakField = plot(ax, [0 0.8], [0 0.8], "--", Color=guide, LineWidth=0.58);
uistack(weakField, "bottom")
xticks(ax, 0:5)
yticks(ax, 0:0.2:1)
xlabel(ax, "$a$")
ylabel(ax, "$\mathrm{B}_j(a)$")
pad_legend(legend([curves; weakField], ["$j = 1/2$", "$j = 1$", "$j = 2$", ...
    "$j = 2,\ a\to 0$"], FontSize=ax.FontSize, Location="southeast"));

exportgraphics(ax, "../Brillouin.pdf", ContentType="vector", BackgroundColor="none")
