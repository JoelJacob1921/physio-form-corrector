"""Joint angle math: turns three body points into the angle at the middle joint."""
from collections import deque

import numpy as np


def calculate_angle(first, middle, last):
    """Return the angle in degrees (0 to 180) at `middle`, between the lines to `first` and `last`.

    Each point is an (x, y) pair. For example, shoulder, elbow, wrist gives the elbow angle.
    """
    # two arrows beginning at the joint: one pointing to each neighbouring point.
    # The angle between those arrows is the joint angle.
    vector_to_first = np.array(first) - np.array(middle)
    vector_to_last = np.array(last) - np.array(middle)

    lengths = np.linalg.norm(vector_to_first) * np.linalg.norm(vector_to_last)
    if lengths == 0:
        # If two points are on top of each other there's no real angle to measure,
        # and dividing by zero below would crash, so we stop here with a clear error.
        raise ValueError("Points must be at different positions to form an angle.")

    # I went with the dot product formula instead of the atan2 version a lot of tutorials use,
    # because it always gives 0-180 degrees, so there's no wrapping past 360 to fix up afterwards.
    cosine = np.dot(vector_to_first, vector_to_last) / lengths
    # Tiny rounding errors can push this a hair past 1 or -1, and arccos crashes on those.
    cosine = np.clip(cosine, -1.0, 1.0)
    return float(np.degrees(np.arccos(cosine)))


class AngleSmoother:
    """Keeps a running average of the last few angle readings so one jumpy frame doesn't throw things off."""

    def __init__(self, window_size=5):
        # A deque with maxlen automatically drops the oldest reading when a new one comes in,
        # so we always average just the most recent few frames.
        self._recent_angles = deque(maxlen=window_size)

    def update(self, angle):
        """Add a new reading and return the smoothed angle."""
        self._recent_angles.append(angle)
        return sum(self._recent_angles) / len(self._recent_angles)