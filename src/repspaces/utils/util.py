"""
Some utilities to help with processing psychophysical data files
"""
import re
import json
import numpy as np
from itertools import combinations

from scipy.io import loadmat

from repspaces.utils.helpers import stimulus_name_to_id


def all_distance_pairs(trial_key):
    trial = trial_key.split(':')
    ref = trial[0]
    pairs = list(combinations(trial[1].split('.'), 2))

    def helper(x):
        return '{},{}<{},{}'.format(ref, x[0], ref, x[1])

    return list(map(helper, pairs))


def ranking_to_pairwise_comparisons(distance_pairs, ranked_stimuli):
    # TODO
    # may need to refactor or delete entirely
    """ Convert ranking data to comparisons of pairs of pairs of stimuli

    @param distance_pairs:
    :type distance_pairs: list
    :param ranked_stimuli:
    :type ranked_stimuli: list
    """
    # ranked_stimuli is a list of lists. each list is a 'repeat'
    rank = {}
    comparisons = {}
    num_repeats = {}
    for stimulus_list in ranked_stimuli:
        for index in range(len(stimulus_list)):
            rank[stimulus_list[index]] = index
        for pair in distance_pairs:
            dists = pair.split('<')
            stim1 = dists[0].split(',')[1]
            stim2 = dists[1].split(',')[1]
            if pair not in comparisons:
                comparisons[pair] = 1 if rank[stim1] < rank[stim2] else 0
                num_repeats[pair] = 1
            else:
                num_repeats[pair] += 1
                if rank[stim1] < rank[stim2]:
                    comparisons[pair] += 1
    return comparisons, num_repeats


def judgments_to_arrays(judgments_dict, repeats):
    """Instead of having trials be a dictionary with keys made of tuples,
    convert judgment keys and values into numpy arrays for faster operations """
    # the indices of the stimuli for each trial's "first" pair of stimuli
    first_pair = np.array([np.array(trial[0]) for trial in judgments_dict.keys()])
    # the indices of the stimuli for each trial's "second" pair of stimuli
    second_pair = np.array([np.array(trial[-1]) for trial in judgments_dict.keys()])
    comparison_counts = np.array([v for k, v in judgments_dict.items()], dtype='float')
    comparison_repeats = np.array([repeats[k] for k, v in judgments_dict.items()], dtype='float')
    return first_pair, second_pair, comparison_counts, comparison_repeats


def matlab_stim_list_to_pylist(stim_list):
    # this is only for when stim_list is a field in metadata <- not for when stim_list
    # is at the top-level as in bwtexture files
    # turn the nested MATLAB-loaded object into one string
    s = str(stim_list[0][0])
    # extract the quoted stimulus names
    items = re.findall(r"'([^']*)'", s)
    # strip padding
    return [x.strip() for x in items]


def read_stim_list(matfile):
    """
    Get the stimulus names from a loaded choice file, without padding.

    The names are in a top-level `stim_list` variable or, in older files, in a `stim_list` field of
    `metadata`. The top-level variable is used first.

    Args:
        matfile (dict):
            Contents of the file, as returned by `scipy.io.loadmat` with default options.

    Returns:
        list: stimulus names (str)

    Raises:
        ValueError: if the file has no stimulus names in either place.
    """
    if "stim_list" in matfile:
        names = np.asarray(matfile["stim_list"]).ravel()
        # each name is a string, or an array holding one string if it was saved as a MATLAB cell array
        return [str(np.asarray(name).ravel()[0]).strip() for name in names]
    if "metadata" in matfile and "stim_list" in (matfile["metadata"].dtype.names or ()):
        return matlab_stim_list_to_pylist(matfile["metadata"]["stim_list"])
    raise ValueError("The choice file has no stimulus names: expected a variable `stim_list`, "
                     "or a field `stim_list` in `metadata`.")


def read_combined_choices(filepath):
    """
    Read a combined choice .mat file and return aggregated pairwise judgments.

    Args:
        filepath (str):
            Path to the combined choice file.

    Returns:
        tuple:
            pairwise_responses, pairwise_num_repeats, metadata, stim_list

            - pairwise_responses (dict): summed judgment counts for each comparison
            - pairwise_num_repeats (dict): number of repeats for each comparison
            - metadata: file metadata; a dict holding only `stim_list` if the file has none
            - stim_list (list): stimulus labels, see `read_stim_list`
    """
    # input path to combined choice file
    matfile = loadmat(filepath)
    responses = matfile["responses"]
    stim_list = read_stim_list(matfile)
    metadata = matfile["metadata"] if "metadata" in matfile else {"stim_list": stim_list}

    colnames = [str(x).strip() for x in matfile["responses_colnames"].ravel()]
    col_idx = {name: i for i, name in enumerate(colnames)}

    pairwise_responses = {}
    pairwise_num_repeats = {}

    for row in responses:
        if "ref" in col_idx:
            ref = int(row[col_idx["ref"]])
            s1 = int(row[col_idx["s1"]])
            s2 = int(row[col_idx["s2"]])
            key = ((ref - 1, s1 - 1), (ref - 1, s2 - 1))
            count = int(row[col_idx["N(D(ref, s1) > D(ref, s2))"]])
            repeats = int(row[col_idx["N_Repeats(D(ref, s1) > D(ref, s2))"]])

        else:
            s1 = int(row[col_idx["s1"]])
            s2 = int(row[col_idx["s2"]])
            s3 = int(row[col_idx["s3"]])
            s4 = int(row[col_idx["s4"]])
            key = ((s1 - 1, s2 - 1), (s3 - 1, s4 - 1))
            count = int(row[col_idx["N(D(s1, s2) > D(s3, s4))"]])
            repeats = int(row[col_idx["N_Repeats(D(s1, s2) > D(s3, s4))"]])

        if key not in pairwise_responses:
            pairwise_responses[key] = count
            pairwise_num_repeats[key] = repeats
        else:
            pairwise_responses[key] += count
            pairwise_num_repeats[key] += repeats

    return pairwise_responses, pairwise_num_repeats, metadata, stim_list


def json_to_pairwise_choice_probs(filepath):
    names_to_id = stimulus_name_to_id()
    with open(filepath) as file:
        ranking_responses_by_trial = json.load(file)

    # break up ranking responses into pairwise judgments
    pairwise_comparison_responses = {}
    pairwise_comparison_num_repeats = {}
    for config in ranking_responses_by_trial:
        comparisons, num_repeats = ranking_to_pairwise_comparisons(all_distance_pairs(config),
                                                                   ranking_responses_by_trial[config]
                                                                   )
        for key, count in comparisons.items():
            pairs = key.split('<')
            stim1, stim2 = pairs[1].split(',')
            stim3, stim4 = pairs[0].split(',')
            new_key = ((names_to_id[stim1], names_to_id[stim2]), (names_to_id[stim3], names_to_id[stim4]))
            if new_key not in pairwise_comparison_responses:
                pairwise_comparison_responses[new_key] = count
                pairwise_comparison_num_repeats[new_key] = num_repeats[key]
            else:
                # if the comparison is repeated in two trials (context design side-effect)
                pairwise_comparison_responses[new_key] += count
                pairwise_comparison_num_repeats[new_key] += num_repeats[key]
    return pairwise_comparison_responses, pairwise_comparison_num_repeats


#         write_choice_probs_to_mat(
#         #     '/Users/suniyya/Dropbox/Research/Thesis_Work/Psychophysics_Aim1/experiments/experiments'
#         #     '/{}_exp/subject-data/preprocessed/{}_{}_exp.json'.format(domain, subject, domain),
#         #     '/Users/suniyya/Desktop', '{}_{}_choices'.format(subject, domain), include_names=False)
