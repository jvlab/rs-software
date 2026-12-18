"""
Tests of the Euclidean, hyperbolic and spherical fits (model/fit_geometric_models.py).

The fits use a few stimuli and choice proportions computed from known coordinates, without
sampling noise, so that the expected results follow from the geometry:
- the model that generated the proportions is the best possible one, and no fit can exceed it;
- when the curvature tends to 0, hyperbolic and spherical distances tend to Euclidean distances.
"""

from itertools import combinations

import numpy as np
import pytest
from scipy.spatial.distance import pdist, squareform

from repspaces.choices.choice_likelihoods import best_model_ll, find_probabilities, random_choice_ll
from repspaces.geometry.hyperbolic import hyperbolic_distances, loid_map
from repspaces.geometry.spherical import sphere_map, spherical_distances
from repspaces.model.fit_geometric_models import (
    hyperbolic_points_of_best_fit, points_of_best_fit, spherical_points_of_best_fit)

REPEATS = 10
POINTS = np.array([[0.0, 0.0], [1.0, 0.0], [0.2, 0.9], [1.3, 1.1], [-0.6, 0.5]])
ALL_FITS = [points_of_best_fit, hyperbolic_points_of_best_fit, spherical_points_of_best_fit]


def fit_settings(*, num_stimuli=len(POINTS), curvature=None):
    settings = {"num_stimuli": num_stimuli, "n_dim": 2, "sigma": 0.5, "tolerance": 1e-7,
                "minimization": "gradient-descent", "max_iterations": 3000, "learning_rate": 5.0}
    if curvature is not None:
        settings["scripts"] = curvature     # the fits read the curvature from the key "scripts"
    return settings


def hyperbolic(points, curvature):
    """Distances in the hyperbolic space, for points centered on their mean as in the fit."""
    return hyperbolic_distances(loid_map((points - points.mean(axis=0)).T, curvature), curvature)


def spherical(points, curvature):
    """Distances in the spherical space, for points centered on their mean as in the fit."""
    return spherical_distances(sphere_map((points - points.mean(axis=0)).T, 1 / curvature), 1 / curvature)


def expected_choices(distances, sigma):
    """Expected counts of every triadic comparison, for a given matrix of distances."""
    n = len(distances)
    keys = [((ref, a), (ref, b)) for ref in range(n)
            for a, b in combinations([s for s in range(n) if s != ref], 2)]
    pairs = np.array(keys)
    probabilities = find_probabilities(distances, pairs[:, 0], pairs[:, 1], sigma)
    return dict(zip(keys, REPEATS * probabilities)), dict.fromkeys(keys, REPEATS)


@pytest.mark.parametrize("fit", ALL_FITS)
@pytest.mark.parametrize("absent", [4, 1], ids=["last stimulus", "middle stimulus"])
def test_a_stimulus_without_judgments_is_an_error(fit, absent):
    counts, repeats = expected_choices(squareform(pdist(POINTS)), sigma=0.5)
    counts = {key: n for key, n in counts.items() if absent not in np.ravel(key)}
    with pytest.raises(ValueError, match="5 stimuli but only 4 are present in the judgments"):
        fit(counts, repeats, fit_settings(curvature=1.0))


@pytest.mark.parametrize("fit, distances_of", [(hyperbolic_points_of_best_fit, hyperbolic),
                                               (spherical_points_of_best_fit, spherical)])
def test_curved_fit_recovers_the_distances_that_generated_the_choices(fit, distances_of):
    curvature = 0.8
    true_distances = distances_of(POINTS, curvature)
    # the curvature is strong enough for the distances to be clearly different from the Euclidean ones
    assert np.abs(true_distances - squareform(pdist(POINTS))).max() > 0.05
    counts, repeats = expected_choices(true_distances, sigma=0.5)

    coordinates, cost = fit(counts, repeats, fit_settings(curvature=curvature))

    lowest_cost = -best_model_ll(counts, repeats)[0]
    chance_cost = -random_choice_ll(counts, repeats)[0]
    assert lowest_cost - 1e-9 <= cost < lowest_cost + 0.01 * (chance_cost - lowest_cost)
    np.testing.assert_allclose(distances_of(coordinates, curvature), true_distances, atol=0.02)


@pytest.mark.parametrize("fit", [hyperbolic_points_of_best_fit, spherical_points_of_best_fit])
def test_curved_fit_tends_to_the_euclidean_fit_at_zero_curvature(fit):
    counts, repeats = expected_choices(squareform(pdist(POINTS)), sigma=0.5)
    # few iterations: the two fits must follow the same path, not only end at the same place
    few = {"max_iterations": 50}
    euclidean, euclidean_cost = points_of_best_fit(counts, repeats, {**fit_settings(), **few})
    curved, curved_cost = fit(counts, repeats, {**fit_settings(curvature=1e-3), **few})
    assert curved_cost == pytest.approx(euclidean_cost, rel=1e-4)
    np.testing.assert_allclose(pdist(curved), pdist(euclidean), atol=1e-3)
