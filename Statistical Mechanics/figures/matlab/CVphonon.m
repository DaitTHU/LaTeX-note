[ax, guide] = sm_plot_axes();
T = linspace(0, 1.2, 1201);
% For theta_D/T >= 50 the relative tail of the heat-capacity integral
% is below 6e-17, so its infinite-limit value is sufficient.
C = (12*pi^4/5)*T.^3;
thermal = T > 1/50;
C(thermal) = 9*T(thermal).^3.*arrayfun(@(t) integral(@debyeKernel, 0, 1/t), T(thermal));
lincomp(plot(ax, T, C));
T0 = linspace(0, 0.234, 1000);
lowT = lincomp(plot(ax, T0, 12*pi^4/5*T0.^3, "--", Color=guide, LineWidth=0.58));
uistack(lowT, "bottom")

sm_readout(ax, [0 1.2], [3 3])
ylim(ax, [0 3.15])
yticks(ax, 0:0.5:3)
xlabel(ax, "$T/\theta_{\mathrm{D}}$")
ylabel(ax, "$C_V/(Nk_{\mathrm{B}})$")

exportgraphics(ax, "../C_Vphonon.pdf", ContentType="vector", BackgroundColor="none")


function f = debyeKernel(x)
f = zeros(size(x));
positive = x > 0;
u = x(positive);
f(positive) = u.^4.*exp(-u)./expm1(-u).^2;
end
