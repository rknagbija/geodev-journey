"""Tests for the red-edge indices."""

import numpy as np

from geodev.rededge import calculate_ndre, red_edge_position


def test_ndre_known_value():
    """NIR 3000 and red edge 1000 give NDRE = 2000 / 4000 = 0.5."""
    assert np.isclose(calculate_ndre(np.array([[1000]]), np.array([[3000]]))[0, 0], 0.5)


def test_rep_known_value():
    """R_re = (400 + 4000) / 2 = 2200, halfway between R700 = 1000 and R740 = 3400: REP = 720 nm."""
    rep = red_edge_position(np.array([400]), np.array([1000]), np.array([3400]), np.array([4000]))
    assert np.isclose(rep[0], 720.0)


def test_rep_shifts_to_shorter_wavelengths_under_stress():
    """Chlorophyll loss raises R670 and R700: the red edge moves to shorter wavelengths."""
    healthy = red_edge_position(
        np.array([400]), np.array([1000]), np.array([3400]), np.array([4000])
    )
    stressed = red_edge_position(
        np.array([600]), np.array([1400]), np.array([3000]), np.array([3600])
    )
    assert stressed[0] < healthy[0]


def test_rep_is_nan_without_a_rising_red_edge():
    """Where R740 is not above R700 (water, bare soil), REP is undefined and must be NaN."""
    rep = red_edge_position(np.array([500]), np.array([600]), np.array([550]), np.array([500]))
    assert np.isnan(rep[0])


def test_rep_is_nan_when_extrapolating():
    """R740 only slightly above R700 makes the formula explode: the result must be NaN."""
    rep = red_edge_position(np.array([400]), np.array([1000]), np.array([1010]), np.array([4000]))
    assert np.isnan(rep[0])
