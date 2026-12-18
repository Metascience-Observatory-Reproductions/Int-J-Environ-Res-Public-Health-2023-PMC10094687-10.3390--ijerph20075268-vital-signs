% Replay the 18 supplementary files of Del-Valle-Soto et al., Int. J. Environ. Res. Public Health
% 2023, 20(7), 5268, from MATLAB's default random stream. Runs in MATLAB and in GNU Octave:
%   octave --no-gui --quiet replay.m
% In Octave the MATLAB default state (Mersenne Twister, seed 5489) is loaded from
% mt19937_seed5489_state.txt; in MATLAB rng('default') gives the same stream.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
u = rand(1800, 1);   % u(1) is stream position 0

% Columns of vital_signs_supplement.csv (after the row number), in stream order:
names = {'HR_s', 'HR_c', 'BF_s', 'BF_c', 'T_s', 'T_c', 'OS_s', 'OS_c', 'TST_s', 'TST_c', ...
         'REMS_s', 'REMS_c', 'DS_s', 'DS_c', 'HRV_s', 'HRV_c', 'S_s', 'S_c'};
% a, b, decimals: file j is round(a + b * u) over stream positions 100*(j-1) .. 100*(j-1) + 99
recipe = [55 49 0; 62 32 0; 13 8 0; 12 6 0; 36.8 1.0 1; 36.5 0.7 1; 89 10 0; 92 7 0; ...
          5 2 0; 6 2 0; 17 5 0; 20 5 0; 8 8 0; 10 10 0; 15 -10 0; 20 -10 0; 4 8 0; 2 8 0];
expected_not_reproduced = [7 17 16 9 7 7 8 9 5 7 13 9 11 7 6 7 15 10];

d = csvread('vital_signs_supplement.csv', 1, 0);
pub = d(:, 2:end);
ok = 0; claimed = 0; failed = false;
for j = 1:18
  g = recipe(j, 1) + recipe(j, 2) * u(100*(j-1) + (1:100));
  scale = 10^recipe(j, 3);
  printed = round(g * scale) / scale;
  k = abs(pub(:, j) - printed) < 1e-9;
  fprintf('%-7s %3d of 100\n', names{j}, nnz(k));
  if 100 - nnz(k) ~= expected_not_reproduced(j)
    failed = true;
  end
  ok = ok + nnz(k);
  claimed = claimed + 100 - expected_not_reproduced(j);
end
fprintf('%d of %d claimed values reproduced in MATLAB/Octave (1800 values in 18 files examined).\n', ok, claimed);
if failed || ok ~= claimed
  exit(1);
end
