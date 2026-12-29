[ax, guide] = sm_plot_axes();
alpha = [-40 : -11, -10 : .1 : 1.3];
fHalf = fermiIntegral(.5, alpha);
fThreeHalves = fermiIntegral(1.5, alpha);
fFiveHalves = fermiIntegral(2.5, alpha);
T = (fThreeHalves * 3 * sqrt(pi) / 4).^(-2/3);
C = 15/4 * fFiveHalves ./ fThreeHalves - 9/4 * fThreeHalves ./ fHalf;

lincomp(plot(ax, [0 T], [0 C]));
t0 = [0 0.30];
lowT = plot(ax, t0, pi^2/2*t0, "--", Color=guide, LineWidth=0.58);
uistack(lowT, "bottom")

sm_readout(ax, [0 2], [1.5 1.5])
axis(ax, [0 2 0 1.58])
yticks(ax, 0:0.5:1.5)
xticks(ax, 0:0.5:2)
xlabel(ax, "$T/T_{\mathrm{F}}$")
ylabel(ax, "$C_V/(Nk_{\mathrm{B}})$")

exportgraphics(ax, "../C_VFermion.pdf", ContentType="vector", BackgroundColor="none")

% Fermi integral F_s(alpha) = -Li_s(-exp(-alpha)).
function F = fermiIntegral(s, alpha)
F = arrayfun(@(a) integral(@(u) 2*u.^(2*s-1)./(exp(u.^2+a)+1), 0, Inf), alpha) / gamma(s);
end
