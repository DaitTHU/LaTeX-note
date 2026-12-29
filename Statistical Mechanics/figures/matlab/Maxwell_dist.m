ax = sm_plot_axes();
kB = 1.38e-23;
NA = 6.02e23;
m = 32e-3 / NA;

T = [100 300 500]';
v = linspace(0, 1000, 10000);
kT = kB * T;
f = 4 * pi * (m./(2*pi*kT)).^1.5 .* exp(-m*v.^2./(2*kT)) .* v.^2;
curves = lincomp(plot(ax, v, f));

yticks(ax, 0:1e-3:4e-3)
xlabel(ax, "$v/(\mathrm{m}\,\mathrm{s}^{-1})$")
ylabel(ax, "$p(v)/(\mathrm{s}\,\mathrm{m}^{-1})$")
pad_legend(legend(curves, "$T = " + T + "\,\mathrm{K}$", FontSize=ax.FontSize, Location="northeast"));

exportgraphics(ax, "../Maxwell_distribution.pdf", ContentType="vector", BackgroundColor="none")
