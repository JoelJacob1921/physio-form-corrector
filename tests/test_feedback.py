"""Tests for the push-up stage tracking in src/feedback.py."""

from feedback import HIPS_MESSAGE, PushUpTracker


def run_through(tracker, elbow_angles):
    """Feed a sequence of elbow angles into the tracker, like frames of a real push-up."""
    for angle in elbow_angles:
        tracker.update(angle)


def test_full_push_up_counts_one_rep():
    tracker = PushUpTracker()
    run_through(tracker, [170, 140, 100, 80, 100, 140, 170])
    assert tracker.reps == 1
    assert tracker.message == "1"


def test_half_push_up_does_not_count():
    tracker = PushUpTracker()
    run_through(tracker, [170, 140, 110, 140, 170])
    assert tracker.reps == 0
    assert tracker.message == "Go lower"


def test_small_wobble_at_the_top_is_ignored():
    # hysteresis.
    tracker = PushUpTracker()
    run_through(tracker, [170, 158, 162, 157, 163, 170])
    assert tracker.reps == 0
    assert tracker.message == ""


def test_rep_with_sagging_hips_counts_but_is_flagged():
    tracker = PushUpTracker()
    for elbow_angle in [170, 140, 80, 140, 170]:
        tracker.update(elbow_angle, body_line_angle=140, knee_angle=175)
    assert tracker.reps == 1
    assert tracker.flagged_reps == 1
    assert tracker.fault_counts == {HIPS_MESSAGE: 1}


def test_summary_lists_reps_and_problems():
    tracker = PushUpTracker()
    for elbow_angle in [170, 80, 170]:
        tracker.update(elbow_angle, body_line_angle=120)
    summary = tracker.summary()
    assert "1 reps (0 with good form)" in summary
    assert HIPS_MESSAGE in summary
