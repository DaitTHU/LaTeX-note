[ax, guide] = sm_plot_axes();
T = linspace(0, 3, 1000);
C = vibrational_heat_capacity(T);
lincomp(plot(ax, T, C));

% Leading low-temperature term over the range where the curves separate.
t = T(T > 0 & T <= 0.40);
beta = 1./t;
lowT = lincomp(plot(ax, [0 t], [0 beta.^2.*exp(-beta)], "--", Color=guide, LineWidth=0.58));
uistack(lowT, "bottom")
sm_readout(ax, [0 3], [1 1])
ylim(ax, [0 1.07])
yticks(ax, 0:0.2:1)
xlabel(ax, "$T/\theta_{\mathrm{v}}$")
ylabel(ax, "$C_{V,\mathrm{v}}/(Nk_{\mathrm{B}})$")

exportgraphics(ax, "../C_Vvib.pdf", ContentType="vector", BackgroundColor="none")
