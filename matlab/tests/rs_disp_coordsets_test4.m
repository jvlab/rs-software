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
rs_disp_coordsets(data_read,setfield(struct,'opts_disp',opts_disp));
%%%%%%save each output from disp
% opts_disp_rep.if_legend=1;
% typenames=data_rep.sas{1}.typenames;
% opts_disp_rep.data_show_method='list';
% %define subsets
% subs{1}.string='bp';
% subs{1}.set_colors='b';
% subs{1}.set_markers='+';
% subs{1}.line_style='-';
% subs{2}.string='bm';
% subs{2}.set_colors='b';
% subs{2}.set_markers='*';
% subs{2}.line_style=':';
% subs{3}.string='ap';
% subs{3}.set_colors='r';
% subs{3}.set_markers='+';
% subs{3}.line_style='-';
% subs{4}.string='rand';
% subs{4}.set_colors='k';
% subs{4}.set_markers='o';
% subs{4}.line_style='none';
% subs{5}.string='am';
% subs{5}.set_colors='r';
% subs{5}.set_markers='*';
% subs{5}.line_style=':';
% %
% opts_disp_rep.connect_data_method='chain';
% opts_disp_rep.callout_amount=0.5;
% %
% for isubs=1:length(subs)
%     opts_disp_rep.set_colors=subs{isubs}.set_colors;
%     opts_disp_rep.set_markers=subs{isubs}.set_markers;
%     opts_disp_rep.data_show_list=find(contains(typenames,subs{isubs}.string));
%     opts_disp_rep.connect_data_linestyles=subs{isubs}.line_style;
%     opts_disp_rep.set_labels=subs{isubs}.string; %only one dataset
%     opts_disp_rep.set_tags=subs{isubs}.string; %so that only some components will be in legend
%     opts_disp_rep.legend_tags={'b','a'}; %what is in the legend
%     if contains(subs{isubs}.string,'m')
%         opts_disp_rep.callout_linestyles={'--'}; %callout line style is -- for am and bm
%     elseif strcmp(subs{isubs}.line_style,'none')
%         opts_disp_rep=rmfield(opts_disp_rep,'callout_linestyles'); %default callout line style if no line for connectoin
%     else
%         opts_disp_rep.callout_linestyles=opts_disp_rep.connect_data_linestyles; 
%     end
%     if contains(subs{isubs}.string,'b')
%         opts_disp_rep.callout_linewidths=2; %thicker lines for callouts for b
%     end
%     opts_disp_rep.callout_colors=opts_disp_rep.set_colors; %use data colors for callouts
%     opts_disp_rep.connect_data_linewidths=3;
%     aux_outs{isubs}.aux_rep_disp=rs_disp_coordsets(data_rep,setfield(struct,'opts_disp',opts_disp_rep));
% end
% if if_save_and_close
%     rs_save_figs(sprintf('./tests/rs_disp_coordsets_testset%1.0f',testset),'all',setfield(struct(),'if_log',1));
% else
%     getinp('1 when ready to close and compare','d',[1 1],1);
% end
% close all;
% %
% fns{1}=sprintf('rs_%s_testset%1.0f',rs_module,testset);
% s=struct;
% s.aux_out=aux_outs;
% rs_save_mat(cat(2,'tests',filesep,fns{1}),s);
% %
% disp('%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%');
% %
% disp(sprintf('testing rs_%s: %s',rs_module,sprintf('testset %1.0f',testset)));
% opts_compare=struct;
% [ifdif{1},opts_used{1}]=rs_benchmark_compare(fns{1},opts_compare);
