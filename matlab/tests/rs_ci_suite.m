function rs_ci_suite(suite_name,if_ignore_svdambig,diff_maxchars,diff_maxlines)
% rs_ci_suite(suite_name,if_ignore_svdambig,diff_maxchars,diff_maxlines)
% runs one MATLAB test suite non-interactively, as continuous integration (CI) does, and raises an
% error if any test differs from its benchmark or a self-checking test fails.
%
% The suites compare their outputs with the files in matlab/benchmarks and only print the number of
% differences; this function turns a nonzero number into an error, so that the CI job fails.
%
% Args:
%   suite_name (char): 'rs_auto_test' or 'rs_auto_choice_test'
%
%   if_ignore_svdambig (int): 1 to tolerate differences in the sign and order of singular vectors
%   (an ambiguity of the singular value decomposition, whose result depends on the numerical
%   libraries), 0 to compare exactly; default is 0
%
%   diff_maxchars, diff_maxlines (int): how much of each difference the summary prints, in characters
%   per line and lines per test; defaults are 70 and 3, as in the suites
%
% Note: Notes
%   - The path is set up from scratch: rs-software with its subfolders, except octave_compat, whose
%     shims must not shadow MATLAB's own functions.
%   - Tests that need keyboard input are skipped (if_auto_skip=1), and figures are saved and closed
%     (if_save_and_close=1).
%   - Run from any folder; the suite runs from matlab, as the tests expect.
%
% Example:
%   rs_ci_suite('rs_auto_test')
%
%  See also: RS_AUTO_TEST, RS_AUTO_CHOICE_TEST.
%
if nargin<2
    if_ignore_svdambig=0;
end
if nargin<3
    diff_maxchars=70;
end
if nargin<4
    diff_maxlines=3;
end
if ~ismember(suite_name,{'rs_auto_test','rs_auto_choice_test'})
    error('rs_ci_suite: unknown suite ''%s'' (use rs_auto_test or rs_auto_choice_test).',suite_name);
end
here=fileparts(mfilename('fullpath'));
toolbox_dir=fileparts(here);
folders=strsplit(genpath(toolbox_dir),pathsep);
folders=folders(~contains(folders,'octave_compat') & ~cellfun(@isempty,folders));
addpath(folders{:});
cd(toolbox_dir);
disp(['MATLAB ' version]);
%
% variables read by the suite script, which runs in this function's workspace
if_auto_skip=1; %#ok<NASGU>
if_save_and_close=1; %#ok<NASGU>
alldiffs=NaN;
eval(suite_name);
%
if isnan(alldiffs)
    error('rs_ci_suite: %s did not report its number of differences.',suite_name);
elseif alldiffs>0
    error('rs_ci_suite: %s: %d test(s) differ from their benchmarks or fail their checks (see the summary above).',suite_name,alldiffs);
end
disp(sprintf('rs_ci_suite: %s: no differences.',suite_name));
end
