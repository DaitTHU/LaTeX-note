% Heteronuclear rotor with vibrational and rotational temperatures near O2.
[ax, guide] = sm_plot_axes();
Tv = 2.23e3;
Tr = 2.40;
T = logspace(-2, 5, 10000);

Ct = 3/2;
Cv = vibrational_heat_capacity(T/Tv);
Cr = rotational_heat_capacity(T/Tr);
[logT, C] = xycomp(log10(T), Ct + Cv + Cr);
plot(ax, 10.^logT, C)

% Link each limiting value on the ordinate to its plateau.
xscale(ax, "log")
axis(ax, [1e-2 1e5 1.2 3.8])
ax.XMinorTick = "off";
sm_readout(ax, [1e-2 0.3; 1e-2 20; 1e-2 4e4]', [1.5 1.5; 2.5 2.5; 3.5 3.5]')
yticks(ax, [1.5 2.5 3.5])
yticklabels(ax, ["$3/2$", "$5/2$", "$7/2$"])
plot(ax, [Tr Tr; Tv Tv]', [1.2 1.29; 1.2 1.29]', "-", Color=guide, LineWidth=0.5)
text(ax, [Tr Tv], [1.32 1.32], ["$\theta_{\mathrm{r}}/\mathrm{K}$", "$\theta_{\mathrm{v}}/\mathrm{K}$"], ...
    HorizontalAlignment="center", VerticalAlignment="bottom")
xlabel(ax, "$T/\mathrm{K}$")
ylabel(ax, "$C_V/(Nk_{\mathrm{B}})$")

exportgraphics(ax, "../C_Vtot.pdf", ContentType="vector", BackgroundColor="none")
