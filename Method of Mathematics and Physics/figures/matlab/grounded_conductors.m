output = fileparts(fileparts(mfilename('fullpath')));
draw_electrostatic_field(fullfile(output,"image_charge_plane.pdf"),"grounded plane")
draw_electrostatic_field(fullfile(output,"image_charge_sphere.pdf"),"grounded sphere")
