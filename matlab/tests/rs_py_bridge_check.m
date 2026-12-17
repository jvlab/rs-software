function nfail=rs_py_bridge_check()
% nfail=rs_py_bridge_check()
% checks that MATLAB can call the Python pipeline (package repspaces, in src) through its Python interface, as
% described in docs/python-matlab-octave.md: stage 1 (raw ranking judgments to a detailed choice
% file) and stage 2 (detailed to combined choice file) are run with run(params) on the example
% dataset in examples/samples (participant S4 of the animal similarity study of Waraich and
% Victor, 2024: 37 animals, 1110 ranking trials), and the files they write are read back in MATLAB.
%
% Run by hand, from any folder, after choosing a Python with pyenv (numpy, scipy and pandas
% installed):  rs_py_bridge_check
% It is not part of rs_auto_test.  Returns the number of failed checks; called without an output,
% it raises an error if any check fails.
%
% Stage 3 (model fitting) is not called from here: the fit forks worker processes, and forking
% from a Python that runs inside MATLAB's process would fork MATLAB itself.
% With MATLAB's default Python interface (in process), a numpy built with Intel's Math Kernel
% Library can crash MATLAB if numpy is loaded after MATLAB has done numerical work; run this check
% in a fresh MATLAB session, or use a numpy installed with pip.
%
%  See also: RS_SUBSET_COORDSETS, RS_SUBSET_CHOICESETS.
%
nfail=0;
here=fileparts(mfilename('fullpath'));
repo_root=fileparts(fileparts(here)); %the repository root, which contains matlab, src and examples
raw_dir=fullfile(repo_root,'examples','samples','unprocessed_ranking_judgments','S4');
py_root=fullfile(repo_root,'src'); %the folder that contains the package repspaces
out_dir=tempname();
cleanup=onCleanup(@() rmdir_if_exists(out_dir));
%
pe=pyenv;
if strlength(string(pe.Version))==0
    error('rs_py_bridge_check: MATLAB has no Python configured; set one with pyenv(''Version'',''/path/to/python'').');
end
% the package is imported as repspaces, so the folder src must be on Python's path
if count(py.sys.path,py_root)==0
    insert(py.sys.path,int32(0),py_root);
end
%
metadata=py.dict(pyargs('exp_name','image','subject','S4','judgment_type','triadic'));
%
% stage 1: raw ranking judgments --> detailed choice file
stage1_dir=fullfile(out_dir,'stage1');
try
    stage1=py.importlib.import_module('repspaces.scripts.write_choice_file_detailed');
    stage1.run(py.dict(pyargs('input_path',raw_dir,'output_dir',stage1_dir,'metadata',metadata)));
    ok=true;
catch err
    disp(err.message);
    ok=false;
end
nfail=nfail+check(ok,'stage 1 runs from MATLAB');
detailed_file=fullfile(stage1_dir,'image_detailed_choices_S4.mat');
if exist(detailed_file,'file')
    d=load(detailed_file);
    %1110 ranking trials, each giving C(8,2)=28 pairwise judgments
    nfail=nfail+check(isequal(size(d.responses),[1110*28 5]),'stage 1 file read in MATLAB: 31080 judgments, 5 columns');
    nfail=nfail+check(size(d.stim_list,1)==37,'stage 1 file read in MATLAB: 37 stimulus names');
else
    nfail=nfail+check(false,'stage 1 writes image_detailed_choices_S4.mat');
end
%
% stage 2: detailed --> combined choice file
stage2_dir=fullfile(out_dir,'stage2');
try
    stage2=py.importlib.import_module('repspaces.scripts.write_choice_file');
    stage2.run(py.dict(pyargs('input_path',detailed_file,'output_dir',stage2_dir,'metadata',metadata)));
    ok=true;
catch err
    disp(err.message);
    ok=false;
end
nfail=nfail+check(ok,'stage 2 runs from MATLAB');
combined_file=fullfile(stage2_dir,'image_choices_S4.mat');
if exist(combined_file,'file')
    c=load(combined_file);
    nfail=nfail+check(isequal(size(c.responses),[5994 5]),'stage 2 file read in MATLAB: 5994 triads, 5 columns');
    nfail=nfail+check(sum(c.responses(:,5))==1110*28,'stage 2 file read in MATLAB: the repeats add up to 31080 judgments');
else
    nfail=nfail+check(false,'stage 2 writes image_choices_S4.mat');
end
%
if nfail==0
    disp('rs_py_bridge_check: ALL PASSED');
elseif nargout==0
    error('rs_py_bridge_check: %d check(s) FAILED',nfail);
else
    disp(sprintf('rs_py_bridge_check: %d check(s) FAILED',nfail));
end
end

function nfail=check(ok,description)
if ok
    fprintf('  pass: %s\n',description);
    nfail=0;
else
    fprintf('  FAIL: %s\n',description);
    nfail=1;
end
end

function rmdir_if_exists(folder)
if exist(folder,'dir')
    rmdir(folder,'s');
end
end
