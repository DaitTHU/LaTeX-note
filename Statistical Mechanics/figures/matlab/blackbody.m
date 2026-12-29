[ax, guide] = sm_plot_axes();
c = 2.998e8;   % m/s
h = 6.626e-34; % J s
kB = 1.38e-23; % J/K

lambda = linspace(1e-8, 3e-6, 1000); % m
T = [3000 4000 5000]'; % K
x = h*c./(kB*T.*lambda);
I = (2*h*c^2./lambda.^5)./expm1(x);

% x in micrometres, B_lambda in MW / (m^2 sr micrometre).
curves = lincomp(plot(ax, 1e6*lambda, 1e-12*I));
I_W = 2*h*c^2./lambda.^5.*exp(-x(end,:));
I_RJ = 2*c*kB*T(end)./lambda.^4;
lincomp(plot(ax, 1e6*lambda, 1e-12*I_W, "--", Color=guide, LineWidth=0.58));
lincomp(plot(ax, 1e6*lambda, 1e-12*I_RJ, "--", Color=guide, LineWidth=0.58), ...
    ylim=[0 15]);
visibleBand = patch(ax, [0.38 0.74 0.74 0.38], [0 0 15 15], ...
    [33 92 132]/255, FaceAlpha=0.09, EdgeColor="none");
uistack(visibleBand, "bottom")

ax.Layer = "top";
xl = xlabel(ax, "$\lambda/\mu\mathrm{m}$");
yl = ylabel(ax, "$B_\lambda/(\mathrm{MW}\,\mathrm{m}^{-2}\,\mathrm{sr}^{-1}\,{\mu\mathrm{m}}^{-1})$");
axis(ax, [0 3 0 15])
text(ax, 0.96, 6.65, "Wien", HorizontalAlignment="right", Color=guide)
text(ax, 1.51, 9.1, "Rayleigh--Jeans", Color=guide)
pad_legend(legend(curves, "$T = " + T + "\,\mathrm{K}$", FontSize=ax.FontSize, Location="northeast"));

export_micrometre_plot("../blackbody.pdf", [xl yl], "none")
