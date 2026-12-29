ax = sm_plot_axes();
x = linspace(-3, 3, 1000);
a = 1./(exp(x) + [-1 0 1]');
a(a < 0 | a > 3.1) = nan;
curves = lincomp(plot(ax, x, a));
sm_readout(ax, [-3 3; 0 0]', [1 1; 0 3]')
pad_legend(legend(curves, ["Bose", "Boltzmann", "Fermi"], ...
    FontSize=ax.FontSize, Location="northeast"));
xlabel(ax, "$\alpha + \beta\varepsilon_i$")
ylabel(ax, "$a_i/\omega_i$")
axis(ax, [-3 3 0 3])

exportgraphics(ax, "../Boltzmann_Bose_Fermi.pdf", ContentType="vector", BackgroundColor="none")
