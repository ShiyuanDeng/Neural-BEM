function run_mrcsi_views(job_file)
% Plan 05 of assess_shape_tracking_ideas: MR-CSI of the published CC-CSI package on several transmitters
% at one frequency. It is activity 37's run_mrcsi.m with the number of sources taken from the job.
%
% Called by comparators.py. The job file holds ``rawdat``: the neutral rows of every view, stacked, as the
% rows of the package's raw table (source angle, receiver angle, GHz, Re/Im total, Re/Im incident, exp(+i w t)).
% Settings and call order are those of the package's Inv_Fresnel_II.m. Departures are marked "row:".
% The package is read only: its folders go on the path and nothing is written there.
job = load(job_file);
upstream = char(job.upstream);
maxNumCompThreads(double(job.threads));
fprintf('MR-CSI views driver: MATLAB %s, compute threads %d\n', version, maxNumCompThreads);

% The package's add_path.m by absolute path, without its three FresnelData folders (measured tables).
toolbox = fullfile(matlabroot, 'toolbox', 'maxwellfdfd-master');
addpath(toolbox);
for name = {'base', 'diff', 'dielconst', 'grid', 'integ', 'io', 'material', 'modesolver', 'petsc', ...
        'shape', 'source', 'vis'}
    addpath(fullfile(toolbox, name{1}));
end
for name = {'classes', 'functions', 'ndSparse_G3_2013_03_13', 'DGradient', 'MaxwellFDFD_add'}
    addpath(fullfile(upstream, name{1}));
end

%% load data
fre             = double(job.frequency_ghz);    % row: one frequency
para.pt         = PT.TM;
NTX             = double(job.sources);          % row: the views of the block
centre          = [0, 0, 0];
xs              = 100;
ys              = 100;
para.m_unit     = 1.5e-3;
regSize         = [-3.0, 3.0; -3.0, 3.0];
para.NTX        = NTX;
para.Tr         = double(job.ring_radius_m);    % row: the row's ring; the package has 1.67 + DTr / 2
para.Rr         = double(job.ring_radius_m);
rawdat          = double(job.rawdat);           % row: columns 1 and 2 are already angles in degrees

%% Configuration
[Emea, ~, Phi, A, chiinv, vJ, Einc, eTotInv, grid3d, pars, ~] ...
    = Pre_InvFresnel_Conf(rawdat, fre, regSize, centre, xs, ys, para);

%% Iteration starts
Phi                 = cellfun(@(x, y) x * y, Phi, pars.omega, 'UniformOutput', false);
rf                  = 1 : length(fre);
pars.bgchi          = 1;
pars.disflag        = false;                    % row: no figures in batch mode (display only)
pars.terflag        = false;
pars.recflag        = false;
pars.omega          = pars.omega(rf);
pars.itenum         = double(job.iterations);
pars.recstr         = 'RecMF_row_MRCSI';

[~, time2, chi2, vJ2, ~] = MR_CSI_Brent(...
    Emea(rf), Phi(rf), A(rf), chiinv(rf), vJ(rf), Einc(rf), eTotInv(rf), pars, []);

%% Save the final contrast on the package's grid: chi(ix, iy) at (x(ix), y(iy))
mesh                    = grid3d{1}.l;          % as experiments/baselines/csi/save_outputs.m
out.chi                 = reshape(full(chi2{1}), pars.Ninv(1), pars.Ninv(2));
out.chi_initial         = reshape(full(chiinv{1}), pars.Ninv(1), pars.Ninv(2));
out.grid_x_primary_m    = para.m_unit * mesh{1, 1}(pars.nx);
out.grid_y_primary_m    = para.m_unit * mesh{2, 1}(pars.ny);
out.Ninv                = pars.Ninv;
out.iterations          = pars.itenum;
out.package_seconds     = time2;
out.data_cost           = norm(Emea{1} - Phi{1} * vJ2{1}, 'fro') ^ 2 / norm(Emea{1}, 'fro') ^ 2;  % its FS
angles                  = unique(rawdat(:, 1), 'stable');
out.source_m            = para.Tr * [cosd(angles), sind(angles)];
out.receiver_count      = numel(pars.Runiq);
out.matlab_version      = version;
out.threads             = maxNumCompThreads;
save(char(job.result), '-struct', 'out', '-v7');
fprintf('MR-CSI views driver: result saved\n');
end
