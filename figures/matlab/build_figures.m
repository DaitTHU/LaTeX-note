function build_figures(courses)
% Without arguments, rebuild the illustrations for all courses.
% Select whole courses ("Quantum Mechanics") or scripts ("Quantum Mechanics/rabi").
arguments
    courses string = string.empty
end
root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
properties = {'DefaultFigureVisible', 'DefaultFigurePosition', 'DefaultFigureCreateFcn'};
previous = get(groot, properties);
restoreDefaults = onCleanup(@() set(groot, properties, previous));
% Keep the page background and plot dimensions independent of the desktop.
set(groot, properties, {'off', [100 100 560 420], @(fig, ~) theme(fig, "light")})

jobs = readtable(fullfile(root, 'figures', 'matlab', 'figures.csv'), ...
    TextType="string", Delimiter=",");
keys = jobs.course + "/" + jobs.script;
if ~isempty(courses)
    unknown = setdiff(courses, [jobs.course; keys]);
    if ~isempty(unknown)
        error('Unknown course or script: %s', strjoin(unknown, ', '))
    end
    jobs = jobs(ismember(jobs.course, courses) | ismember(keys, courses), :);
end
for row = 1:height(jobs)
    filename = fullfile(jobs.course(row), 'figures', 'matlab', jobs.script(row) + ".m");
    fprintf('Drawing %s -> %s\n', filename, jobs.outputs(row))
    try
        run_script(fullfile(root, filename))
    catch err
        fprintf(2, 'Failed: %s -> %s\n', filename, jobs.outputs(row))
        rethrow(err)
    end
    close all
end
end

function run_script(filename)
% Scripts use their own workspace, including those that start with clear.
run(filename)
end
