"""Tests for the joint angle math in src/angles.py."""

import pytest

from angles import calculate_angle


def test_l_shape_is_90_degrees():
    assert calculate_angle((1, 0), (0, 0), (0, 1)) == pytest.approx(90)


def test_straight_line_is_180_degrees():
    # A fully locked-out arm or a perfectly straight body should read as 180.
    assert calculate_angle((0, 0), (1, 0), (2, 0)) == pytest.approx(180)


def test_folded_back_is_0_degrees():
    assert calculate_angle((2, 0), (0, 0), (1, 0)) == pytest.approx(0)


def test_diagonal_is_45_degrees():
    assert calculate_angle((1, 0), (0, 0), (1, 1)) == pytest.approx(45)


def test_swapping_outer_points_gives_same_angle():
    # Elbow angle shouldn't change whether we list shoulder or wrist first.
    assert calculate_angle((1, 0), (0, 0), (1, 1)) == pytest.approx(calculate_angle((1, 1), (0, 0), (1, 0)))


def test_overlapping_points_raise_an_error():
    with pytest.raises(ValueError):
        calculate_angle((0, 0), (0, 0), (1, 1))