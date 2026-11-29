"""Push-up tracking file: notes which stage of the push-up the user is in and counts reps."""

from config import BOTTOM_ELBOW_ANGLE, LOCKED_OUT_ELBOW_ANGLE, REP_START_ELBOW_ANGLE


class PushUpTracker:
    """Counts push-ups by following the elbow angle through the stages of each rep."""

    def __init__(self):
        self.reps = 0
        self.message = ""
        self._in_rep = False
        self._reached_bottom = False

    def update(self, elbow_angle):
        """Feeds in the latest elbow angle; updates the rep count and signal when a rep is completed."""
        if not self._in_rep:
            # Stage 1: at the top. Continue being in this stage till the elbow angle bends below the threshold.
            if elbow_angle < REP_START_ELBOW_ANGLE:
                self._in_rep = True
                self._reached_bottom = False
            return

        # Stage 2: on the way down (or back up). Remember if they ever got deep enough.
        if elbow_angle < BOTTOM_ELBOW_ANGLE:
            self._reached_bottom = True

        # Stage 3: arms locked out again, so the rep is over. It only counts if they got low enough.
        if elbow_angle > LOCKED_OUT_ELBOW_ANGLE:
            self._in_rep = False
            if self._reached_bottom:
                self.reps += 1
                self.message = str(self.reps)
            else:
                self.message = "Go lower"