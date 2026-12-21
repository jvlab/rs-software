% rs_disp_coordsets_test4: demonstrate display of datasets with several customizations
%
% options illustrated:
%    * typenames can differ among sets
%    * alternative symbol labels
%    * connections between points of a set may differ in color
% 
%  See also:  RS_DISP_COORDSETS, RS_DISP_COORDSETS_TEST1.
%
%testing is in several sets, each of which contains (by rs_auto_test) one test, so ntests=1 but testset may be > 1
rs_module='disp_coordsets';
%
%section to force btc defaults, even if rs_aux_defaults.mat has been created or modified
if ~exist('aux_force_filename') aux_force_filename='rs_aux_defaults_btc.mat'; end
auxs_force=struct;
opts_needed={'opts_read','opts_rays','opts_check','opts_qpred','opts_align','opts_import','opts_knit','opts_disp'};
for k=1:length(opts_needed)
    auxs_force.(opts_needed{k})=rs_aux_force(opts_needed{k},[],aux_force_filename);
end
%
testset=4; 
ntests=1;
%
if ~exist('if_save_and_close')
    if_save_and_close=0;
end
if if_save_and_close==0
    if_save_and_close=getinp('1 to save and close all figures','d',[0 1]);
end
if if_save_and_close
    close all;
end
aux_outs=cell(1);
%
filenames={'./samples/animals/image_coords_S3','./samples/animals/image_coords_S4','./samples/animals/image_coords_S5'};
nfiles=length(filenames);
aux_in=auxs_force;
aux_in.opts_read=setfields(auxs_force.opts_read,{'input_type','if_auto','if_log'},{1,1,1});
aux_in.nsets=length(filenames);
%
[data_read,aux_read]=rs_get_coordsets(filenames,aux_in);
%
opts_disp=auxs_force.opts_disp;
%
% repeated plots into same axis, with different subsets of data and different colors and symbols
% 
opts_disp_subs{1}=opts_disp;
opts_disp_subs{2}=opts_disp;
opts_disp_subs{3}=opts_disp;
opts_disp_subs{4}=opts_disp;
%%%%%%save each output from disp
% %
for isubs=1:length(opts_disp_subs)
    aux_outs{isubs}.aux_disp=rs_disp_coordsets(data_read,setfield(struct,'opts_disp',opts_disp_subs{isubs}));
end
if if_save_and_close
    rs_save_figs(sprintf('./tests/rs_disp_coordsets_testset%1.0f',testset),'all',setfield(struct(),'if_log',1));
else
    getinp('1 when ready to close and compare','d',[1 1],1);
end
close all;
%
fns{1}=sprintf('rs_%s_testset%1.0f',rs_module,testset);
s=struct;
s.aux_out=aux_outs;
rs_save_mat(cat(2,'tests',filesep,fns{1}),s);
%
disp('%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%');
%
disp(sprintf('testing rs_%s: %s',rs_module,sprintf('testset %1.0f',testset)));
opts_compare=struct;
[ifdif{1},opts_used{1}]=rs_benchmark_compare(fns{1},opts_compare);
