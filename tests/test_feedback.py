"""Tests for the push-up stage tracking in src/feedback.py."""

from feedback import PushUpTracker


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
