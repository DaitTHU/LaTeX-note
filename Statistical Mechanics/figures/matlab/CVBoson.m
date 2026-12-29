ax = sm_plot_axes();
% Fixed density: T/Tc = [zeta(3/2)/Li_{3/2}(exp(-alpha))]^(2/3).
% Use the limiting value at Tc separately because Li_{1/2}(1) diverges.
alpha = [logspace(-6, -1, 120), linspace(.11, 2, 190)];
gHalf = boseIntegral(.5, alpha);
gThreeHalves = boseIntegral(1.5, alpha);
gFiveHalves = boseIntegral(2.5, alpha);
zetaThreeHalves = 2.612375348685488;
zetaFiveHalves = 1.341487257250917;
T = (zetaThreeHalves ./ gThreeHalves).^(2/3);
C = 15/4 * gFiveHalves ./ gThreeHalves - 9/4 * gThreeHalves ./ gHalf;

T0 = linspace(0, 1);
Cmax = 15/4 * zetaFiveHalves / zetaThreeHalves;
C0 = Cmax * T0.^1.5;
curve = lincomp(plot(ax, [T0 T], [C0 C]));
plot(ax, 1, Cmax, ".", Color=curve.Color, MarkerSize=8)
sm_readout(ax, [0 1 1], [Cmax Cmax 0])
sm_readout(ax, [0 4], [1.5 1.5])

axis(ax, [0 4 0 2.12])
xticks(ax, 0:4)
yticks(ax, [0 0.5 1 1.5 Cmax])
yticklabels(ax, ["0", "0.5", "1", "1.5", "1.926"])
xlabel(ax, "$T/T_{\mathrm{C}}$")
ylabel(ax, "$C_V/(Nk_{\mathrm{B}})$")

exportgraphics(ax, "../C_VBoson.pdf", ContentType="vector", BackgroundColor="none")

function g = boseIntegral(s, alpha)
% The substitution x = u^2 removes the square root at the lower limit.
g = arrayfun(@(a) integral(@(u) 2*u.^(2*s-1)./expm1(u.^2+a), 0, Inf), alpha) / gamma(s);
end
