% rs_disp_coordsets_test4: demonstrate display of datasets with several customizations
%
% options illustrated:
%    * typenames can differ among sets
%    * alternative labels for stimuli
%    * connections between points of a record may differ in color from the color used for the points
%    * list mode to specify connections witin between points of a rec ord
%    * list mode to sepcify points to connect between records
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
nsubs=4;
%
%isub 1: labels identical
%isub 2: labels differ, data connected
%isub 3: labels differ but are overridden, data connected; connect colors overridden
%isub 4: labels differ but differnces not enabled (warning issued, no plot created)
%
nstims=length(data_read.sas{1}.typenames);
opts_disp_subs=cell(1,nsubs);
data_reads=cell(1,nsubs);
for isub=1:nsubs
    opts_disp_subs{isub}=opts_disp;
    opts_disp_subs{isub}.fig_name=sprintf('variant %1.0f',isub);
    opts_disp_subs{isub}.data_label_setsel_method='all';
    opts_disp_subs{isub}.data_label_method='list';
    opts_disp_subs{isub}.data_label_list=[1:2:nstims];
    %
    %
    opts_disp_subs{isub}.connect_sets_method='chain';
    opts_disp_subs{isub}.connect_sets_data_method='list';
    opts_disp_subs{isub}.connect_sets_data_list=[9:8:nstims];
    %
    data_reads{isub}=data_read;
    if ismember(isub,[2 3 4])
            opts_disp_subs{isub}.connect_data_method='list';
            opts_disp_subs{isub}.connect_data_list=[[1:4:nstims-1]',[2:4:nstims]'];
            data_reads{isub}.sas{3}.typenames=upper(data_reads{isub}.sas{3}.typenames); %alternative stimululs labels
    end
    if ismember(isub,[2 3])
        opts_disp_subs{isub}.data_label_typenames_vary=1;
    end
    if ismember(isub,3)
        opts_disp_subs{isub}.data_label_override=cellstr(fliplr(char(data_reads{isub}.sas{1}.typenames))); %override with names in reverse
        opts_disp_subs{isub}.connect_data_colors={[.2 .4 .7],'r'};
    end
end
%
for isub=1:nsubs
    aux_outs{isub}.aux_disp=rs_disp_coordsets(data_reads{isub},setfield(struct,'opts_disp',opts_disp_subs{isub}));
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
