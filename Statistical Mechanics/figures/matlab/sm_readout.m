function sm_readout(ax, x, y)
% Project a point or a limiting value onto the axes without hiding the data.
guides = plot(ax, x, y, "--", Color="#868D94", LineWidth=0.40);
uistack(guides, "bottom")
end
