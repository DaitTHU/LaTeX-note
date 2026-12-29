ax = sm_plot_axes();
p = 0.5;
N = [100 1000 10000];

for n = N
    x = 0:n;
    f = binomial_mass(n, p);
    lincomp(plot(ax, x/n, f*n));
end

xticks(ax, 0:0.25:1)
yticks(ax, 0:20:80)
xlabel(ax, "$x$")
ylabel(ax, "$f(x)$")
pad_legend(legend(ax, "$N = " + N + "$", FontSize=ax.FontSize, Location="northeast"));

exportgraphics(ax, "../ML_distribution.pdf", ContentType="vector", BackgroundColor="none")
