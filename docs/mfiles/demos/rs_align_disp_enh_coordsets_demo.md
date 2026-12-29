# rs_align_disp_enh_coordsets_demo
Demonstration workflow for enahnced display of several dataasets and their consensus, for domains that have stimulus coordinates

Workflow:

 - data files are read and ray structure extracted
 - data files are aligned (coordinates each stimulus are placed in corresponding rows)
 - a consensus is calculated by rotating each dataset so that the coordinates are as closely matched as possible
 - the consensus is rotated into the space of its principal components
 - the component datasets, i.e., the original datasets after rotatation to the consensus, are extracted
 - the components and the consensus are concatenated and jointly displayed in several formats

Plot options illustrated:

 - choice of dimension and coordinates to plot
 - several plots into same figure
 - custom arrangement of subplots
 - custom axis labels
 - custom labeling of datasets based on subject ID and paradigm name
 - custom selection of which points to label
 - use of ray structure to display rays, rings, and nearest neighbor connections
 - selection of data points to label based on length of stimulus name, and how this interacts with plotting rays
 - extra panel for legend
 - custom plot size
 - custom data label font size
 - margins between datasets

Also illustrates:

 - default legend labeling for enhanced plots
 - silencing logging for `rs_get_coordsets`, `rs_align_coordsets`, `rs_knit_coordsets`
 - multiple plots into same figure
 - extraction of ray informaton from components
 - assignment of colors to data points

See also:  [rs_disp_coordsets](rs_disp_coordsets.md), [rs_disp_enh_coordsets](rs_disp_enh_coordsets.md), [psg_typenames2colors](psg_typenames2colors.md), [rs_save_figs](rs_save_figs.md)

%section to force btc defaults, even if rs_aux_defaults.mat has been created or modified

```matlab
if ~exist('aux_force_filename') aux_force_filename='rs_aux_defaults_btc.mat'; end
auxs_force=struct;
opts_needed={'opts_read','opts_rays','opts_check','opts_align','opts_qpred','opts_knit','opts_disp','opts_disp_enh'};
for k=1:length(opts_needed)
    auxs_force.(opts_needed{k})=rs_aux_force(opts_needed{k},[],aux_force_filename);
end
```

## Set up four groups of three datasets each
Each group has the representational spaces for a set of texture stimuli
(Victor and Conte, VSS 2026) from three subjects, with one file per subject

```matlab
filename_paradigms{1}={... 
    './samples/bwtextures/bgca3pt_coords_BL_sess01_10.mat',... 
    './samples/bwtextures/bgca3pt_coords_MC_sess01_10.mat',... 
    './samples/bwtextures/bgca3pt_coords_NF_sess01_10.mat'};
filename_paradigms{2}={
    './samples/bwtextures/bcpm3pt_coords_BL_sess01_10.mat',...
    './samples/bwtextures/bcpm3pt_coords_MC_sess01_10.mat',...
    './samples/bwtextures/bcpm3pt_coords_ZK_sess01_10.mat'};
filename_paradigms{3}={
    './samples/bwtextures/bcpp55qpt_coords_BL_sess01_10.mat',...
    './samples/bwtextures/bcpp55qpt_coords_MC_sess01_10.mat',...
    './samples/bwtextures/bcpp55qpt_coords_ZK_sess01_10.mat'};
filename_paradigms{4}={
    './samples/bwtextures/bcpm24pt_coords_BL_sess01_10.mat',...
    './samples/bwtextures/bcpm24pt_coords_MC_sess01_10.mat',...
    './samples/bwtextures/bcpm24pt_coords_ZK_sess01_10.mat'};
nparas=length(filename_paradigms);
nenh=4; %number of varieties of enhanced plots
ncgps=2; %number of coordinate groups that will be generated via the 'keeplow' option for 'rs_disp_coordsets' (groups are [1 2 3],[1 2 4])
label_maxlength=6; %max length of a stimulus label
haxes_all=cell(1+ncgps,1+nenh); %top two rows for coordinate groups, final row for extra plot with legend; standard plot in first column, enhanced plots in other columns
haxes=cell(ncgps,1);
aux_outs=cell(nparas,1+nenh);
```

Plot each paradigm separately. Plots will appear below each other

```matlab
for ipara=1:nparas
    filenames=filename_paradigms{ipara};
    nfiles=length(filenames);
    aux_in=auxs_force;
    aux_in.opts_read=setfields(aux_in.opts_read,{'input_type','if_auto','if_log'},{1,1,0});
    aux_in.nsets=nfiles;
    disp(sprintf(' group %1.0f: %2.0f files',ipara,nfiles))
```

<div class="demo-indent" style="margin-left: 4ch" markdown="1">

Read the coordinates of each set of three files with a single call to `rs_get_coordsets` and extract the `ray structure`

</div>

```matlab
    [data_read,aux_read]=rs_get_coordsets(filenames,aux_in);
    if_ok=1;
    for ifile=1:nfiles
        rays=aux_read.rayss{ifile};
        if isempty(rays)
            disp(sprintf(' file %1.0f: %70s: ray structure not created',ifile,filenames{ifile}))
            if_ok=0;
        else
            disp(sprintf(' file %1.0f: %70s: %3.0f rays, %3.0f rings, %3.0f pairs',ifile,filenames{ifile},rays.nrays,rays.nrings,rays.npairs))
        end
    end
```

<div class="demo-indent" style="margin-left: 4ch" markdown="1">

Align data (coordinates for each stimulus are placed in corresponding rows)

</div>

```matlab
    aux_align_def=auxs_force.opts_align;
    aux_align_def.opts_align.if_log=0;
    [data_align,aux_align]=rs_align_coordsets(data_read,aux_align_def);
    aux_knit_def=auxs_force.opts_knit;
```

<div class="demo-indent" style="margin-left: 4ch" markdown="1">

Create a consensus datset, and rotate the consensus into PCA space

</div>

```matlab
    aux_knit_def.opts_knit.if_log=0;
    aux_knit_def.opts_knit.if_pca=1; %rotate to PCA
    [data_consensus,aux_knit]=rs_knit_coordsets(data_align,aux_knit_def);
    data_disp=aux_knit.components;
    rays_use=aux_knit.rayss{1};
```

<div class="demo-indent" style="margin-left: 4ch" markdown="1">

Choose datapoints to label: only label if the stimulus name is <=6 chars

</div>

```matlab
    data_label_list=[];
    nstims=data_disp.sas{1}.nstims;
    for istim=1:nstims
        if length(data_disp.sas{1}.typenames{istim})<=label_maxlength
            data_label_list(end+1)=istim;
        end
    end
```

<div class="demo-indent" style="margin-left: 4ch" markdown="1">

Open a figure and set up subplots: each row for a coordinate group,
first column for standard plot, later columns for enhanced plots

</div>

```matlab
    hfig=figure;
    for icgp=1:ncgps+1
        for icol=1:nenh+1
            haxes_all{icgp,icol}=subplot(ncgps+1,1+nenh,icol+(icgp-1)*(nenh+1));
        end
    end
    opts_disp=auxs_force.opts_disp;
    opts_disp.fig_handle=hfig;
    for icgp=1:ncgps+1 %extra panel for legend
        opts_disp.axis_handles{icgp}=haxes_all{icgp,1};
    end
    opts_disp.fig_name=sprintf('paradigm %1.0f: %s',ipara,data_read.sets{1}.paradigm_name);
```

<div class="demo-indent" style="margin-left: 4ch" markdown="1">

take set labels from subject ID

</div>

```matlab
    for ifile=1:nfiles
        opts_disp.set_labels{ifile}=data_read.sets{ifile}.subj_id;
    end
    opts_disp.data_label_method='list';
    opts_disp.data_label_list=data_label_list;
    opts_disp.data_label_font_size=7;
    opts_disp.axis_label_prefix='pc';
    opts_disp.dim_select=4;
    opts_disp.coord_group_method='keeplow';
    opts_disp.if_legend=-1; %extra panel just for legend
```

<div class="demo-indent" style="margin-left: 4ch" markdown="1">

create standard plot, all datasets superimposed

</div>

```matlab
    aux_outs{ipara,1}=rs_disp_coordsets(data_disp,setfield(struct,'opts_disp',opts_disp));
```

```matlab
    opts_disp2_base=opts_disp;
    opts_disp2_base.fig_position=[50 80 1400 800];
    opts_disp2_base.set_offsets='margin_fraction';
    opts_disp2_base.set_offsets_margin_fraction=ones(1,opts_disp.dim_select);
    opts_disp2_base.set_offsets_coordchoices='last';
```

<div class="demo-indent" style="margin-left: 4ch" markdown="1">

enhanced plot 1: show points and rays, legend will be set labels

</div>

```matlab
    ienh=1;
    opts_disp_enh=auxs_force.opts_disp_enh;
    opts_disp_enh.if_points=1;
    opts_disp_enh.if_rays=1;
    opts_disp_enh.if_rings=0;
    opts_disp_enh.if_nbrs=0;
    opts_disp2=opts_disp2_base;
    for icgp=1:ncgps+1 %set up axis handles
        opts_disp2.axis_handles{icgp}=haxes_all{icgp,1+ienh};
    end
    opts_disp2=rmfield(opts_disp2,'data_label_method'); %remove custom label selection so all rays are labeled
    opts_disp2=rmfield(opts_disp2,'data_label_list');
    aux_outs{ipara,1+ienh}=rs_disp_enh_coordsets(data_disp,setfields(struct,{'opts_disp','opts_disp_enh'},{opts_disp2,opts_disp_enh}),rays_use);
```

<div class="demo-indent" style="margin-left: 4ch" markdown="1">

enhanced plot 2: show points and rings, legend will be set labels

</div>

```matlab
    ienh=2;
    for icgp=1:ncgps+1
        opts_disp2.axis_handles{icgp}=haxes_all{icgp,1+ienh};
    end
    opts_disp_enh=auxs_force.opts_disp_enh;
    opts_disp_enh.if_points=1;
    opts_disp_enh.if_rays=0;
    opts_disp_enh.if_rings=1;
    opts_disp_enh.if_nbrs=0;
    opts_disp2=opts_disp2_base;
    for icgp=1:ncgps+1 %set up axis handles
        opts_disp2.axis_handles{icgp}=haxes_all{icgp,1+ienh};
    end
    aux_outs{ipara,1+ienh}=rs_disp_enh_coordsets(data_disp,setfields(struct,{'opts_disp','opts_disp_enh'},{opts_disp2,opts_disp_enh}),rays_use);
```

<div class="demo-indent" style="margin-left: 4ch" markdown="1">

enhanced plot 3: show points and nearest neighbors, legend will be set labels

</div>

```matlab
    ienh=3;
    opts_disp_enh=auxs_force.opts_disp_enh;
    opts_disp_enh.if_points=1;
    opts_disp_enh.if_rays=0;
    opts_disp_enh.if_rings=0;
    opts_disp_enh.if_nbrs=1;
    opts_disp2=opts_disp2_base;
    for icgp=1:ncgps+1 %set up axis handles
        opts_disp2.axis_handles{icgp}=haxes_all{icgp,1+ienh};
    end
    aux_outs{ipara,1+ienh}=rs_disp_enh_coordsets(data_disp,setfields(struct,{'opts_disp','opts_disp_enh'},{opts_disp2,opts_disp_enh}),rays_use);
```

<div class="demo-indent" style="margin-left: 4ch" markdown="1">

enhanced plot 4: show rays and nearest neigbhbors, legend will label rays

</div>

```matlab
    ienh=4;
      opts_disp_enh=auxs_force.opts_disp_enh;
    opts_disp_enh.if_points=0;
    opts_disp_enh.if_rays=1;
    opts_disp_enh.if_rings=0;
    opts_disp_enh.if_nbrs=1;
    opts_disp2=opts_disp2_base;
    for icgp=1:ncgps+1 %set up axis handles
        opts_disp2.axis_handles{icgp}=haxes_all{icgp,1+ienh};
    end
    opts_disp2=rmfield(opts_disp2,'data_label_method');  %remove custom label selection so all rays are labeled
    opts_disp2=rmfield(opts_disp2,'data_label_list');
    aux_outs{ipara,1+ienh}=rs_disp_enh_coordsets(data_disp,setfields(struct,{'opts_disp','opts_disp_enh'},{opts_disp2,opts_disp_enh}),rays_use);
```

```matlab
end %ipara
```

Output:

```text
 group 1:  3 files
 file 1:                   ./samples/bwtextures/bgca3pt_coords_BL_sess01_10.mat:   4 rays,   3 rings,   6 pairs
 file 2:                   ./samples/bwtextures/bgca3pt_coords_MC_sess01_10.mat:   4 rays,   3 rings,   6 pairs
 file 3:                   ./samples/bwtextures/bgca3pt_coords_NF_sess01_10.mat:   4 rays,   3 rings,   6 pairs
 group 2:  3 files
 file 1:                   ./samples/bwtextures/bcpm3pt_coords_BL_sess01_10.mat:   4 rays,   3 rings,   8 pairs
 file 2:                   ./samples/bwtextures/bcpm3pt_coords_MC_sess01_10.mat:   4 rays,   3 rings,   8 pairs
 file 3:                   ./samples/bwtextures/bcpm3pt_coords_ZK_sess01_10.mat:   4 rays,   3 rings,   8 pairs
 group 3:  3 files
 file 1:                 ./samples/bwtextures/bcpp55qpt_coords_BL_sess01_10.mat:   2 rays,   0 rings,  40 pairs
 file 2:                 ./samples/bwtextures/bcpp55qpt_coords_MC_sess01_10.mat:   2 rays,   0 rings,  40 pairs
 file 3:                 ./samples/bwtextures/bcpp55qpt_coords_ZK_sess01_10.mat:   2 rays,   0 rings,  40 pairs
 group 4:  3 files
 file 1:                  ./samples/bwtextures/bcpm24pt_coords_BL_sess01_10.mat:   4 rays,   1 rings,  24 pairs
 file 2:                  ./samples/bwtextures/bcpm24pt_coords_MC_sess01_10.mat:   4 rays,   1 rings,  24 pairs
 file 3:                  ./samples/bwtextures/bcpm24pt_coords_ZK_sess01_10.mat:   4 rays,   1 rings,  24 pairs
```

![rs_align_disp_enh_coordsets_demo_chunk16_fig1](../../images/demos/rs_align_disp_enh_coordsets_demo_chunk16_fig1.png)

![rs_align_disp_enh_coordsets_demo_chunk16_fig2](../../images/demos/rs_align_disp_enh_coordsets_demo_chunk16_fig2.png)

![rs_align_disp_enh_coordsets_demo_chunk16_fig3](../../images/demos/rs_align_disp_enh_coordsets_demo_chunk16_fig3.png)

![rs_align_disp_enh_coordsets_demo_chunk16_fig4](../../images/demos/rs_align_disp_enh_coordsets_demo_chunk16_fig4.png)