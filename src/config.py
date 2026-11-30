"""Important angle thresholds for the push-up counter in degrees. All in one place so easier to tune."""

# Elbow angle between shoulder and elbow and elbow to wrist in degrees.
LOCKED_OUT_ELBOW_ANGLE = 160  #160 or >, arm is locked out
BOTTOM_ELBOW_ANGLE = 90  # below 90 degrees counts as one rep.
# A rep only technically starts once the elbow bends past this. Leaving a gap below the locked-out
# angle stops tiny wobbles around 160 at the top from being mistaken for a new rep.
REP_START_ELBOW_ANGLE = 145

# Body-line angle between the shoulder,hip, and ankle. A straight plank is close to 180.
MIN_BODY_LINE_ANGLE = 160  # below this, the hips have dropped or lifted out of line
# Knee angle from hip to knee to ankle. Legs should stay straight for the whole push-up.
MIN_KNEE_ANGLE = 150  # below this, the knees are bending and/ or droppping to floor.
