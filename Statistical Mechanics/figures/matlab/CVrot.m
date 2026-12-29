[ax, guide] = sm_plot_axes();
T = linspace(0, 3, 1000);
C = rotational_heat_capacity(T);
lincomp(plot(ax, T, C));

t = linspace(0.001, 0.604, 1000);
lowT = lincomp(plot(ax, t, 12*exp(-2./t)./t.^2, "--", Color=guide, LineWidth=0.58));
uistack(lowT, "bottom")
sm_readout(ax, [0 3], [1 1])
xlabel(ax, "$T/\theta_{\mathrm{r}}$")
ylabel(ax, "$C_{V,\mathrm{r}}/(Nk_{\mathrm{B}})$")

exportgraphics(ax, "../C_Vrot.pdf", ContentType="vector", BackgroundColor="none")
