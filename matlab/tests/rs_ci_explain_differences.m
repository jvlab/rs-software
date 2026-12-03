function rs_ci_explain_differences(max_lines_per_file)
% rs_ci_explain_differences(max_lines_per_file)
% explains how the outputs of the MATLAB tests differ from their benchmarks: for each array of
% numbers that differs, it says whether the difference is a change of sign, a reordering, or a
% change of values, and how large it is.
%
% The test suites (rs_auto_test, rs_auto_choice_test) only report where outputs differ. Many
% differences between MATLAB releases are ambiguities of the results, not changes of results: a
% singular vector or a principal component is defined only up to its sign, and the order of equal
% components, or of the cut planes of a piecewise-affine fit, is arbitrary. This function tells
% these cases apart, so that they can be fixed in the code or tolerated in the tests.
%
% Args:
%   max_lines_per_file (int): at most this many differing arrays are reported per file; default is 40
%
% Note: Notes
%   - Run from matlab, or from anywhere with matlab on the path, after a test suite has written its
%     outputs to matlab/tests; each output file is compared with the file of the same name in
%     matlab/benchmarks.
%   - Two numbers are equal when they differ by at most 1e-5, the tolerance of the suites.
%   - Some tests declare outputs whose columns may change sign (option signflips of
%     rs_benchmark_compare); the suites do not count those, but this function lists them too.
%   - Verdicts, for an array a (test) compared with b (benchmark) of the same size:
%       - 'sign flip': a = -b
%       - 'signs flipped in columns [..]' (or rows): a equals b after changing the sign of those
%         columns (rows)
%       - 'reordered along dimension k [order]': a equals b after reordering its slices along
%         dimension k (for example, swapped cut planes or renumbered pieces), possibly with
%         changes of sign, which are listed
%       - 'different': none of the above; the largest absolute and relative differences are given
%
%  See also: RS_CI_SUITE, RS_BENCHMARK_COMPARE.
%
if nargin<1
    max_lines_per_file=40;
end
toolbox_dir=fileparts(fileparts(mfilename('fullpath')));
test_dir=fullfile(toolbox_dir,'tests');
bench_dir=fullfile(toolbox_dir,'benchmarks');
files=dir(fullfile(test_dir,'*.mat'));
nfiles=0;
for ifile=1:length(files)
    name=files(ifile).name;
    if ~exist(fullfile(bench_dir,name),'file')
        continue
    end
    t=load(fullfile(test_dir,name));
    b=load(fullfile(bench_dir,name));
    lines=compare_value(t,b,'',{});
    if isempty(lines)
        continue
    end
    nfiles=nfiles+1;
    fprintf('==== %s: %d differing array(s)\n',name,length(lines));
    for k=1:min(length(lines),max_lines_per_file)
        fprintf('  %s\n',lines{k});
    end
    if length(lines)>max_lines_per_file
        fprintf('  ... %d more\n',length(lines)-max_lines_per_file);
    end
end
fprintf('rs_ci_explain_differences: %d output file(s) differ from their benchmarks (including sign flips that the suites tolerate)\n',nfiles);
end

function lines=compare_value(a,b,path,lines)
% walks structures and cell arrays in parallel and adds one line per differing array of numbers
if isstruct(a) && isstruct(b)
    if ~isequal(size(a),size(b))
        lines{end+1}=sprintf('%s: struct arrays of different sizes %s and %s',path,mat2str(size(a)),mat2str(size(b)));
        return
    end
    names=intersect(fieldnames(a),fieldnames(b));
    for k=1:numel(a)
        for f=1:length(names)
            lines=compare_value(a(k).(names{f}),b(k).(names{f}),sprintf('%s(%d).%s',path,k,names{f}),lines);
        end
    end
elseif iscell(a) && iscell(b)
    if ~isequal(size(a),size(b))
        lines{end+1}=sprintf('%s: cell arrays of different sizes %s and %s',path,mat2str(size(a)),mat2str(size(b)));
        return
    end
    for k=1:numel(a)
        lines=compare_value(a{k},b{k},sprintf('%s{%d}',path,k),lines);
    end
elseif (isnumeric(a) || islogical(a)) && (isnumeric(b) || islogical(b)) && ~isempty(a)
    verdict=classify(double(a),double(b));
    if ~isempty(verdict)
        lines{end+1}=sprintf('%s %s: %s',path,mat2str(size(a)),verdict);
    end
end
end

function verdict=classify(a,b)
% empty if a and b are equal within the tolerance, otherwise a description of the difference
tol=1e-5;
verdict='';
if ~isequal(size(a),size(b))
    verdict=sprintf('different sizes (benchmark %s)',mat2str(size(b)));
    return
end
same=@(x,y) all(x(:)==y(:) | abs(x(:)-y(:))<=tol | (isnan(x(:)) & isnan(y(:))));  % x==y covers equal infinite values
if same(a,b)
    return
end
if same(a,-b)
    verdict='sign flip of the whole array';
    return
end
if ismatrix(a)
    for dim=[2 1]
        flips=sign_flips(a,b,dim,same);
        if ~isempty(flips)
            what={'rows','columns'};
            verdict=sprintf('signs flipped in %s %s',what{dim},mat2str(flips));
            return
        end
    end
end
for dim=1:ndims(a)
    [order,signs]=match_slices(a,b,dim,same);
    if ~isempty(order) && ~isequal(order,1:size(a,dim))
        verdict=sprintf('reordered along dimension %d: slice k of the test is slice %s(k) of the benchmark',dim,mat2str(order));
        if any(signs<0)
            verdict=sprintf('%s, with the signs of slices %s flipped',verdict,mat2str(find(signs<0)));
        end
        return
    end
end
d=abs(a(:)-b(:));
scale=max(abs(b(:)));
verdict=sprintf('different: max |difference| %.3g (relative to the largest benchmark value %.3g)',max(d),max(d)/max(scale,eps));
end

function flips=sign_flips(a,b,dim,same)
% the indices of the rows (dim 1) or columns (dim 2) whose sign is flipped, if that explains the
% whole difference; empty otherwise
flips=[];
n=size(a,dim);
for k=1:n
    if dim==1
        x=a(k,:); y=b(k,:);
    else
        x=a(:,k); y=b(:,k);
    end
    if same(x,y)
        continue
    elseif same(x,-y)
        flips(end+1)=k; %#ok<AGROW>
    else
        flips=[];
        return
    end
end
end

function [order,signs]=match_slices(a,b,dim,same)
% order(k): the slice of b along dimension dim that slice k of a equals, up to sign; empty if the
% slices of a are not a reordering of those of b
n=size(a,dim);
order=zeros(1,n);
signs=ones(1,n);
used=false(1,n);
for k=1:n
    x=slice(a,dim,k);
    found=false;
    for j=find(~used)
        y=slice(b,dim,j);
        if same(x,y)
            order(k)=j; used(j)=true; found=true; break
        elseif same(x,-y)
            order(k)=j; signs(k)=-1; used(j)=true; found=true; break
        end
    end
    if ~found
        order=[]; signs=[];
        return
    end
end
end

function s=slice(a,dim,k)
index=repmat({':'},1,ndims(a));
index{dim}=k;
s=a(index{:});
end
