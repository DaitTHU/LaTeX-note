function draw_electrostatic_field(filename, geometry)
% Meridional sections; z points right. The common window is in units of d
% for plane boundaries and a for spheres. All panels show both sides of z.
arguments
    filename
    geometry (1,1) string {mustBeMember(geometry,["grounded plane","grounded sphere","dielectric planes","dielectric sphere"])}
end
zWindow = [-2.15 2.65];
xTop = 1.40;
xBottom = -xTop;
if geometry == "dielectric planes"
    rows = 2;
else
    rows = 1;
end

% Keep a margin for a material label above and a z scale below each section.
zLimits = zWindow + [-.12 .24];
xLimits = [xBottom-.47 xTop+.38];
rowHeight = diff(xLimits);
gap = .15;
height = rows*rowHeight + (rows-1)*gap;
widthCm = 10.5;
fig = figure(Units='centimeters',Position=[2 2 widthCm widthCm*height/diff(zLimits)],Color='w');
for row = 1:rows
    bottom = (rows-row)*(rowHeight+gap)/height;
    ax = axes(fig,Position=[0 bottom 1 rowHeight/height], ...
        XLim=zLimits,YLim=xLimits,DataAspectRatio=[1 1 1],Visible='off');
    hold(ax,'on')
    switch geometry
        case "grounded plane"
            plane(ax,zWindow,xBottom,xTop,-1)
        case "dielectric planes"
            ratios = [3 1/3];
            plane(ax,zWindow,xBottom,xTop,(1-ratios(row))/(1+ratios(row)))
        case "grounded sphere"
            groundedSphere(ax,zWindow,xBottom,xTop)
        case "dielectric sphere"
            dielectricSphere(ax,zWindow,xBottom,xTop)
    end
end
exportgraphics(fig,filename,ContentType='vector',BackgroundColor='white',Padding='figure')
end

function plane(ax,zRange,low,high,beta)
% beta=q'/q. In z>=0 the same point-source formula covers all three cases.
if beta == -1
    leftTint = [.91 .91 .91];
    rightTint = [1 1 1];
    leftLabel = '$\Phi=0$';
    rightLabel = '';
else
    rightTint = [.78 .87 .92];
    if beta < 0
        leftTint = [.48 .66 .78];
        leftLabel = '$\varepsilon_2=3\varepsilon_1$';
    else
        leftTint = [.94 .97 .99];
        leftLabel = '$\varepsilon_2=\varepsilon_1/3$';
    end
    rightLabel = '$\varepsilon_1$';
end
fill(ax,[zRange(1) 0 0 zRange(1)],[low low high high],leftTint,EdgeColor='none')
fill(ax,[0 zRange(2) zRange(2) 0],[low low high high],rightTint,EdgeColor='none')
plot(ax,[0 0],[low high],'k',LineWidth=1)
label(ax,-1.02,high+.18,leftLabel)
if ~isempty(rightLabel)
    label(ax,1.22,high+.18,rightLabel)
end
% Start at the same boundary crossings in every panel so the change of
% direction can be compared at a fixed point, independently of line density.
edges = [0 0 0 0 .37 .99 1.68 2.35 zRange(2) zRange(2); ...
         .19 .50 .83 1.17 high high high high .80 .26];
options = odeset('RelTol',1e-8,'AbsTol',1e-10);
for edge = edges
    radialDistance = norm(edge-[1;0]);
    [~, path] = ode45(@(r,p) planarTangent(p,beta), ...
        linspace(radialDistance,.027,70),edge,options);
    path = flipud(path);
    if edge(1)==0 && beta~=-1
        % In medium 2 the field is radial about z=1, the effective source.
        zEnd = max(zRange(1),1-high/edge(2));
        z = linspace(0,zEnd,40)';
        path = [path; z(2:end) edge(2)*(1-z(2:end))];
    end
    fieldLine(ax,path(:,1),path(:,2),.60)
    fieldLine(ax,path(:,1),-path(:,2),.60)
end
if beta == -1
    fieldLine(ax,[1 0],[0 0],.60)
else
    fieldLine(ax,[1 zRange(1)],[0 0],.60)
end
fieldLine(ax,[1 zRange(2)],[0 0],.60)
charge(ax,1,0,1,true)
charge(ax,-1,0,sign(beta),false)
scaleAxis(ax,zRange,low,[-1 0 1],{"$z_{q'}=-d$","$0$","$z_q=d$"})
end

function tangent = planarTangent(point,beta)
fromSource = point-[1;0];
fromImage = point+[1;0];
field = fromSource/norm(fromSource)^3 + beta*fromImage/norm(fromImage)^3;
tangent = field/dot(field,fromSource/norm(fromSource));
end

function groundedSphere(ax,zRange,low,high)
% Radius a=1; source at d=2, image at a^2/d=1/2, q'/q=-1/2.
theta = linspace(0,2*pi,300);
fill(ax,cos(theta),sin(theta),[.91 .91 .91],EdgeColor='none')
% Trace the exact exterior field from q. Stop at the actual surface, or
% at the edge of the common viewing window when the field escapes it.
options = odeset('RelTol',1e-8,'AbsTol',1e-10,'MaxStep',.04, ...
    'Events',@(s,p) stopAtBoundary(p,zRange,high));
for angle = 0:15:180
    p = [2;0]+.028*[cosd(angle);sind(angle)];
    [~, path] = ode45(@(s,p) sphereDirection(p),[0 14],p,options);
    fieldLine(ax,path(:,1),path(:,2),.63)
    if angle~=0 && angle~=180
        fieldLine(ax,path(:,1),-path(:,2),.63)
    end
end
% Lines arriving on the far hemisphere can leave the plotting window
% between q and the surface. Integrate back from the surface to recover
% the visible part; reverse the path so the arrows still point along E.
for angle = [90 112 134 157 180]
    p = (1+1e-7)*[cosd(angle);sind(angle)];
    [~, path] = ode45(@(s,p) -sphereDirection(p),[0 14],p,options);
    path = flipud(path);
    fieldLine(ax,path(:,1),path(:,2),.65)
    if angle ~= 180
        fieldLine(ax,path(:,1),-path(:,2),.65)
    end
end
plot(ax,cos(theta),sin(theta),'k',LineWidth=1)
plot(ax,0,0,'k.',MarkerSize=6)
label(ax,-.37,.39,'$\Phi=0$')
charge(ax,2,0,1,true)
charge(ax,.5,0,-1,false)
scaleAxis(ax,zRange,low,[-1 0 .5 1 2],{"$-a$","$0$","$a^2/d$","$a$","$z_q=d$"})
label(ax,.5,.22,"$q'$")
end

function tangent = sphereDirection(p)
source = p-[2;0];
image = p-[.5;0];
field = source/norm(source)^3 - .5*image/norm(image)^3;
tangent = field/norm(field);
end

function [value,terminal,direction] = stopAtBoundary(p,zRange,high)
value = [norm(p)-1; p(1)-zRange(1); zRange(2)-p(1); high-abs(p(2)); norm(p-[2;0])-.026];
terminal = ones(size(value));
direction = -ones(size(value));
end

function dielectricSphere(ax,zRange,low,high)
% eps=4 eps_0, p/(4 pi eps_0 a^3 E_0)=1/2. Follow E only outside;
% the interior segments are parallel to z. x is the signed transverse position.
theta = linspace(0,2*pi,300);
fill(ax,cos(theta),sin(theta),[.48 .66 .78],EdgeColor='none')
transverse = [0 .30 .56 .78 .94 1.16 1.32];
options = odeset('RelTol',1e-9,'AbsTol',1e-11, ...
    'Events',@(z,h) stopAtHeight(h,high));
for x = transverse
    zSurface = sqrt(max(0,1-x^2));
    [zRight,xRight] = ode45(@(z,h) dielectricSlope(z,h), ...
        linspace(zSurface,zRange(2),100),x,options);
    [zLeft,xLeft] = ode45(@(z,h) dielectricSlope(z,h), ...
        linspace(zSurface,-zRange(1),90),x,options);
    indices = 1:numel(zRight);
    if zSurface==0
        indices = indices(2:end);
    end
    z = [-flipud(zLeft); zRight(indices)];
    h = [flipud(xLeft); xRight(indices)];
    fieldLine(ax,z,h,.81)
    if x > 0
        fieldLine(ax,z,-h,.81)
    end
end
plot(ax,cos(theta),sin(theta),'k',LineWidth=1)
% Choose points between field lines for the bound surface charge signs.
for y = [-.69 -.15 .15 .69]
    x = sqrt(1-y^2)-.13;
    markSign(ax,x,y,1,[.52 .12 .05],.046)
    markSign(ax,-x,y,-1,[.12 .22 .43],.046)
end
label(ax,0,high+.18,'$\varepsilon=4\varepsilon_0$')
label(ax,1.69,high+.18,'$\mathbf{E}_0$')
fieldLine(ax,[1.99 2.49],[high+.18 high+.18],1)
scaleAxis(ax,zRange,low,[-1 0 1],{"$-a$","$0$","$a$"})
end

function [value,terminal,direction] = stopAtHeight(h,high)
value = high-h;
terminal = 1;
direction = -1;
end

function slope = dielectricSlope(z,x)
r = hypot(z,x);
ez = 1 + .5*(3*z^2/r^5 - 1/r^3);
ex = 1.5*z*x/r^5;
slope = ex/ez;
end

function fieldLine(ax,z,x,fraction)
% Put an arrow at a fixed fraction of arc length; the physical size of its
% triangle is identical across the drawings and independent of the ODE steps.
ink = [.13 .19 .23];
plot(ax,z,x,Color=ink,LineWidth=.83)
lengths = [0;cumsum(hypot(diff(z(:)),diff(x(:))))];
segment = find(lengths(2:end)>=fraction*lengths(end),1);
if isempty(segment) || lengths(end)<.2
    return
end
ds = lengths(segment+1)-lengths(segment);
if ds<=0
    return
end
t = (fraction*lengths(end)-lengths(segment))/ds;
direction = [z(segment+1)-z(segment),x(segment+1)-x(segment)]/ds;
tip = [z(segment),x(segment)]+t*ds*direction;
base = tip-.105*direction;
side = .025*[-direction(2),direction(1)];
points = [tip;base+side;base-side];
fill(ax,points(:,1),points(:,2),ink,EdgeColor='none')
end

function scaleAxis(ax,zRange,low,ticks,tickLabels)
y = low-.14;
ink = [.26 .29 .31];
plot(ax,[zRange(1) zRange(2)],[y y],Color=ink,LineWidth=.58)
fill(ax,zRange(2)+[0 -.087 -.087],y+[0 .022 -.022],ink,EdgeColor='none')
label(ax,zRange(2)+.13,y,'$z$')
for i = 1:numel(ticks)
    plot(ax,[ticks(i) ticks(i)],y+[-.035 .035],Color=ink,LineWidth=.65)
    label(ax,ticks(i),y-.16,tickLabels{i})
end
end

function charge(ax,z,x,polarity,isReal)
r = .078;
theta = linspace(0,2*pi,55);
if isReal
    face = [1 1 1];
    ink = [.12 .12 .12];
else
    face = [.36 .36 .36];
    ink = [1 1 1];
end
fill(ax,z+r*cos(theta),x+r*sin(theta),face,EdgeColor=[.13 .13 .13],LineWidth=.88)
markSign(ax,z,x,polarity,ink,.043)
end

function markSign(ax,z,x,polarity,color,halfLength)
plot(ax,z+[-1 1]*halfLength,[x x],Color=color,LineWidth=.88)
if polarity > 0
    plot(ax,[z z],x+[-1 1]*halfLength,Color=color,LineWidth=.88)
end
end

function label(ax,z,x,content)
text(ax,z,x,content,Interpreter='latex',FontSize=10.5, ...
    HorizontalAlignment='center',VerticalAlignment='middle')
end
