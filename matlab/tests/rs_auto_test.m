%rs_auto_test: run all tests in automatic mode
if ~exist('if_auto_skip')  if_auto_skip=1; end %by default, skip modules that require keyboard input
if ~exist('if_ignore_svdambig') if_ignore_svdambig=0; end
if ~exist('diff_maxchars') diff_maxchars=70; end 
if ~exist('diff_maxlines') diff_maxlines=3; end
if ~exist('if_save_and_close') if_save_and_close=1; end %for graphics tests
if ~exist('aux_force_filename') aux_force_filename='rs_aux_defaults_btc.mat'; end %so that tests run with btc defaults
%
r=struct;
%
%self-checking tests: they compare with values worked out in the test itself, not with benchmarks,
%and need Python with numpy and scipy (see docs/python-matlab-octave.md); skipped without Python.
%They run first: with MATLAB's Python interface, a numpy built with Intel's Math Kernel Library (as in
%anaconda's default channel) can crash MATLAB if it is loaded after MATLAB has used its own copy of that library.
selfcheck_modules={'rs_subset_coordsets_test','rs_subset_choicesets_test'};
r_selfcheck=struct;
if exist('OCTAVE_VERSION','builtin')
    if_python=(system('python3 -c "import numpy, scipy"')==0);
else
    selfcheck_pe=pyenv;
    if_python=(strlength(string(selfcheck_pe.Version))>0);
end
for isc=1:length(selfcheck_modules)
    selfcheck_name=selfcheck_modules{isc};
    r_selfcheck.(selfcheck_name)=[]; %empty: skipped
    if if_python
        try
            r_selfcheck.(selfcheck_name)=feval(selfcheck_name);
        catch selfcheck_err
            disp(sprintf('%s stopped with an error: %s',selfcheck_name,selfcheck_err.message));
            r_selfcheck.(selfcheck_name)=NaN;
        end
    end
end
%
clear ifdif
rs_aux_customize_test;
r.(rs_module).ifdif=ifdif;
r.(rs_module).aux_outs=aux_outs;
%
%input modules
clear ifdif
rs_get_coordsets_test;
r.(rs_module).ifdif=ifdif;
r.(rs_module).data_outs=data_outs;
r.(rs_module).aux_outs=aux_outs;
%
clear ifdif
rs_read_coorddata_test;
r.(rs_module).ifdif=ifdif;
r.(rs_module).data_outs=data_outs;
r.(rs_module).aux_outs=aux_outs;
r.(rs_module).ifdif2_data=ifdif2_data;
r.(rs_module).ifdif2_aux=ifdif2_aux;
%
clear ifdif
rs_import_coordsets_test;
r.(rs_module).ifdif=ifdif;
r.(rs_module).data_outs=data_outs;
r.(rs_module).aux_outs=aux_outs;
%
%manipulation modules
clear ifdif
rs_align_coordsets_test;
r.(rs_module).ifdif=ifdif;
r.(rs_module).data_outs=data_outs;
r.(rs_module).aux_outs=aux_outs;
%
clear ifdif
rs_knit_coordsets_test;
r.(rs_module).ifdif=ifdif;
r.(rs_module).data_outs=data_outs;
r.(rs_module).aux_outs=aux_outs;
%
clear ifdif
rs_xform_specify_test;
r.(rs_module).ifdif=ifdif;
r.(rs_module).data_reads=data_reads;
r.(rs_module).xforms=xforms;
r.(rs_module).aux_outs=aux_outs;
%
clear ifdif
rs_xform_specify_apply_test;
r.(rs_module).ifdif=ifdif;
r.(rs_module).data_reads=data_reads;
r.(rs_module).xforms=xforms;
r.(rs_module).aux_outs=aux_outs;
r.(rs_module).data_outs=data_outs;
%
%fitting transformations
clear ifdif
rs_geofit_test;
r.(rs_module).ifdif=ifdif;
r.(rs_module).gfs=gfs;
r.(rs_module).xs=xs;
r.(rs_module).aux_outs=aux_geofits;
%
clear ifdif
rs_geofit_pw_test;
r.(rs_module).ifdif=ifdif;
r.(rs_module).gfs=gfs;
r.(rs_module).xs=xs;
r.(rs_module).aux_outs=aux_geofits;
%
%graphics modules
clear ifdif
rs_plot_style_test;
r.(rs_module).ifdif=ifdif;
r.(rs_module).aux_outs=aux_outs;
r.(rs_module).aux_outs{1}='dummy'; %so that it is not empty
%
clear ifdif
rs_disp_coordsets_test1;
rs_module_aug=cat(2,rs_module,sprintf('%1.0f',testset));
r.(rs_module_aug).ifdif=ifdif;
r.(rs_module_aug).aux_outs=aux_outs;
%
clear ifdif
rs_disp_coordsets_test2;
rs_module_aug=cat(2,rs_module,sprintf('%1.0f',testset));
r.(rs_module_aug).ifdif=ifdif;
r.(rs_module_aug).aux_outs=aux_outs;
%
clear ifdif
rs_disp_coordsets_test3;
rs_module_aug=cat(2,rs_module,sprintf('%1.0f',testset));
r.(rs_module_aug).ifdif=ifdif;
r.(rs_module_aug).aux_outs=aux_outs;
%
clear ifdif
rs_disp_coordsets_test4;
rs_module_aug=cat(2,rs_module,sprintf('%1.0f',testset));
r.(rs_module_aug).ifdif=ifdif;
r.(rs_module_aug).aux_outs=aux_outs;
%
%variance analysis
clear ifdif
rs_vara_coordsets_test;
r.(rs_module).ifdif=ifdif;
r.(rs_module).vara_stats=vara_stats;
r.(rs_module).aux_outs=aux_outs;
%
disp('%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%')
disp('results of comparisons with benchmarks')
disp('%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%')
disp(sprintf('date: %s',date))
disp(sprintf('working directory: %s',pwd))
disp(pwd);
ver
rs_modules=fieldnames(r);
alldiffs=0;
summ_strings=cell(1,length(rs_modules));
for irs=1:length(rs_modules)
    rs_module=rs_modules{irs};
    diff_list=zeros(1,length(r.(rs_module).ifdif(:)));
    run_list=zeros(1,length(r.(rs_module).ifdif(:)));
    for id=1:length(r.(rs_module).ifdif(:)) %r.(rs_module).ifdif is [submodules x tests/submodules]
        diff_list(id)=~isempty(r.(rs_module).ifdif{id});
        run_list(id)=~isempty(r.(rs_module).aux_outs{id});
    end
    r.(rs_module).diff_list=reshape(diff_list,size(r.(rs_module).ifdif));
    summ_strings{irs}=...
        sprintf('%20s: %3.0f tests of %3.0f show differences (%3.0f skipped in auto mode)',rs_module,sum(diff_list),sum(run_list),length(run_list)-sum(run_list));
    disp(summ_strings{irs});
    if sum(diff_list)>0
        nsubmodules=size(r.(rs_module).ifdif,1);
        for idiff=find(diff_list>0)
            disp(sprintf(' test %2.0f (sequential test %3.0f, sub-module %3.0f):',idiff,...
                ceil(idiff/nsubmodules),mod(idiff-1,nsubmodules)+1));
            diff_show=r.(rs_module).ifdif{idiff};
            if size(diff_show,2)>diff_maxchars
                diff_show=diff_show(:,1:diff_maxchars);
            end
            if size(diff_show,1)>diff_maxlines
                diff_show=strvcat(diff_show(1:diff_maxlines-1,:),'  ...',diff_show(end,:));
            end
            disp(diff_show);
        end
        alldiffs=alldiffs+sum(diff_list);
    end
end
for isc=1:length(selfcheck_modules)
    selfcheck_name=selfcheck_modules{isc};
    selfcheck_n=r_selfcheck.(selfcheck_name);
    if isempty(selfcheck_n)
        disp(sprintf('%20s: skipped (needs Python with numpy and scipy)',selfcheck_name));
    elseif isnan(selfcheck_n)
        disp(sprintf('%20s: stopped with an error (see above)',selfcheck_name));
        alldiffs=alldiffs+1;
    else
        disp(sprintf('%20s: %3.0f self-checks failed',selfcheck_name,selfcheck_n));
        alldiffs=alldiffs+selfcheck_n;
    end
end
disp(sprintf('run with if_auto_skip=%1.0f, if_ignore_svdambig=%1.0f, if_save_and_close=%1.0f',...
    if_auto_skip,if_ignore_svdambig,if_save_and_close));
disp(sprintf('total number of tests with differences: %4.0f',alldiffs));
r_diffs=struct;
if alldiffs>0
    disp('%%%%%%%%%%%%%%%%%%%%%%')
    disp('summary of differences')
    disp('%%%%%%%%%%%%%%%%%%%%%%')
    for irs=1:length(rs_modules)
        rs_module=rs_modules{irs};
        if sum(r.(rs_module).diff_list(:))>0
            disp(summ_strings{irs});
            r_diffs.(rs_module)=r.(rs_module);
        end
    end
    disp('Consider re-running with if_ignore_svdambig=1 to ignore differences related to implementations of singular value decomposition');
    disp(sprintf('Consider re-running with diff_maxchars or diff_maxlines set to larger values (currently: %4.0f and %4.0f ) to show more differences',diff_maxchars,diff_maxlines));
    disp('Look in r_diffs for details of differences');
    disp(r_diffs);
end
