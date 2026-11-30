"""Push-up tracking file: notes which stage of the push-up the user is in and counts reps."""
import time

from config import (
    BOTTOM_ELBOW_ANGLE,
    LOCKED_OUT_ELBOW_ANGLE,
    MIN_BODY_LINE_ANGLE,
    MIN_KNEE_ANGLE,
    REP_START_ELBOW_ANGLE,
)

HIPS_MESSAGE = "Fix YO BUTT TWIN"
KNEES_MESSAGE = "KEEP THEM LEGS STRAIGHT"

class PushUpTracker:
    """Counts push-ups by following the elbow angle through the stages of each rep. It also flags reps
    where the users hips or knees are out of position."""

    def __init__(self):

        self.reps = 0
        self.flagged_reps = 0
        #this would show how many reps had each problem, for example: {"Fix YO BUTT TWIN": 3, "KEEP DEM LEGS STRAIGHT": 1} 
        # if the user did 3 reps with their hips out of position and 1 with their knees bent.
        self.fault_counts = {}
        self.message = ""
        self.message_time = 0.0
        self._in_rep = False
        self._reached_bottom = False
        self._faults_this_rep = set()  

    def summary(self):
        """Return an end-of-set report: total reps, how many had good form, and what to work on."""
        good_reps = self.reps - self.flagged_reps
        lines = [f"Set complete: {self.reps} reps ({good_reps} with good form)"]
        for fault, count in sorted(self.fault_counts.items()):
            lines.append(f"  - {fault}: {count} rep(s)")
        return "\n".join(lines)
    
    def _set_message(self, text):
        # Recording when each message was said lets the screen (and later the voice) tell a
        # brand-new message apart from an old one, even if it's the same words twice in a row.
        self.message = text
        self.message_time = time.monotonic()

    def update(self, elbow_angle, body_line_angle=180.0, knee_angle=180.0):
        """Feed in the latest angles; updates the count, flags, and message when a rep finishes."""
        if not self._in_rep:
            # Stage 1: at the top. We wait here until the arms clearly start bending.
            if elbow_angle >= REP_START_ELBOW_ANGLE:
                return
            # a fast rep can bend past the start ad reach the bottom in a frame
            # so after starting the rep, we check the same frame below 
            self._start_rep()

        # Stage 2: on the way down (or back up). Note if they got deep enough and watch their form.
        if elbow_angle < BOTTOM_ELBOW_ANGLE:
            self._reached_bottom = True
        self._check_form(body_line_angle, knee_angle)

        # Stage 3: arms locked out again, so the rep is over.
        if elbow_angle > LOCKED_OUT_ELBOW_ANGLE:
            self._finish_rep()
    
    def _start_rep(self):
        self._in_rep = True
        self._reached_bottom = False
        self._faults_this_rep = set()

    def _check_form(self, body_line_angle, knee_angle):
        # A set means each problem is only recorded once per rep, even though we check every frame.
        if body_line_angle < MIN_BODY_LINE_ANGLE:
            self._faults_this_rep.add(HIPS_MESSAGE)
        if knee_angle < MIN_KNEE_ANGLE:
            self._faults_this_rep.add(KNEES_MESSAGE)

    def _finish_rep(self):
        self._in_rep = False
        if not self._reached_bottom:
            self._set_message("Go lower")
            return
        
        self.reps += 1
        if not self._faults_this_rep:
            self._set_message(str(self.reps))
            return
        
        self.flagged_reps += 1
        for fault in self._faults_this_rep:
            self.fault_counts[fault] = self.fault_counts.get(fault, 0) + 1
        self._set_message(f"{self.reps}." + ",".join(sorted(self._faults_this_rep)))

