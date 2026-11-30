"""Entry point: opens the webcam and shows the live feed in a window."""

import sys
import time

import cv2
from angles import AngleSmoother, calculate_angle
from audio import Speaker
from feedback import PushUpTracker
from pose import PoseDetector, draw_skeleton, get_facing_side_joints


CAMERA_INDEX = 0
WINDOW_NAME = "Physio Form Corrector"
QUIT_KEY = "q"
MAX_FAILED_READS = 30
RETRY_DELAY_SECONDS = 0.1
TEXT_COLOR = (0, 0, 255)  
MESSAGE_DISPLAY_SECONDS = 1.5
# red (OpenCV uses BGR, so red comes last)


def open_camera(index):
    """Open the webcam at the given index, or exit with a helpful message if it can't."""
    camera = cv2.VideoCapture(index)
    if not camera.isOpened():
        # On the first run, macOS shows a camera-permission prompt. If it's denied,
        # OpenCV doesn't say what went wrong, so we explain the likely cause ourselves.
        print(
            f"Could not open camera {index}. Check that no other application is using it, and that "
            "your terminal/VS Code has camera access in System Settings -> Privacy & Security -> Camera."
        )
        # Exit code 1 means "ended because of an error"; 0 would mean success.
        sys.exit(1)
    return camera


def show_angles(frame, elbow_angle, body_line_angle, knee_angle):
    """Write the current joint angles in the corner so we can see exactly what the app is measuring."""
    lines = [
        f"Elbow: {elbow_angle:.0f}",
        f"Body line: {body_line_angle:.0f}",
        f"Knee: {knee_angle:.0f}",
    ]
    for row, text in enumerate(lines):
        cv2.putText(frame, text, (20, 40 + row * 35), cv2.FONT_HERSHEY_SIMPLEX, 1, TEXT_COLOR, 2)


def show_progress(frame, reps, message, message_time):
    """Show a big rep count in the corner and pop corrections up in the middle of the screen."""
    height, width = frame.shape[:2]
    draw_outlined_text(frame, str(reps), (20, height - 40), scale=4, thickness=8)

    # Corrections show in the middle for a moment, then clear so the screen doesn't stay cluttered.
    # After a good rep the message is just the count, which the corner already shows.
    recently_said = time.monotonic() - message_time < MESSAGE_DISPLAY_SECONDS
    if recently_said and message != str(reps):
        (text_width, text_height), _ = cv2.getTextSize(message, cv2.FONT_HERSHEY_SIMPLEX, 2, 5)
        centered = ((width - text_width) // 2, (height + text_height) // 2)
        draw_outlined_text(frame, message, centered, scale=2, thickness=5)

def draw_outlined_text(frame, text, position, scale, thickness):
    """Draw text with a thick black outline so it stays readable on light or dark backgrounds."""
    cv2.putText(frame, text, position, cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), thickness + 4)
    cv2.putText(frame, text, position, cv2.FONT_HERSHEY_SIMPLEX, scale, TEXT_COLOR, thickness)


def main():
    camera = open_camera(CAMERA_INDEX)
    try:
        detector = PoseDetector()
    except FileNotFoundError as error:
        # If the model file is missing there's nothing useful we can do, so we hand the
        # camera back and show our "here's how to fix it" message instead of a weird error.
        camera.release()
        print(error)
        sys.exit(1)

    # Each angle has its own smoother, since each one keeps a memory of recent readings.
    elbow_smoother = AngleSmoother()
    body_line_smoother = AngleSmoother()
    knee_smoother = AngleSmoother()
    push_up_tracker = PushUpTracker()
    speaker = Speaker()
    last_spoken_time = 0.0
    failed_reads = 0
    while True:
        frame_ok, frame = camera.read()
        if not frame_ok:
            # macOS cameras return empty frames instantly while warming up, so we
            # pause between retries and only give up after around 3 seconds of failures.
            failed_reads += 1
            if failed_reads >= MAX_FAILED_READS:
                print("Lost the camera feed. Exiting.")
                break
            time.sleep(RETRY_DELAY_SECONDS)
            continue
        failed_reads = 0

        # Mirror the image so it behaves like a mirror for the user, which feels more natural.
        frame = cv2.flip(frame, 1)
        landmarks = detector.detect(frame)
        if landmarks is None:
            # Nobody's in view (or it's too dark to tell), so it say so on screen
            # instead of leaving the user wondering why nothing is happening.
            cv2.putText(frame, "No person detected", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, TEXT_COLOR, 2)
        else:
            draw_skeleton(frame, landmarks)
            height, width = frame.shape[:2]
            joints = get_facing_side_joints(landmarks, width, height)
            elbow_angle = elbow_smoother.update(
                calculate_angle(joints["shoulder"], joints["elbow"], joints["wrist"])
            )
            body_line_angle = body_line_smoother.update(
                calculate_angle(joints["shoulder"], joints["hip"], joints["ankle"])
            )
            knee_angle = knee_smoother.update(
                calculate_angle(joints["hip"], joints["knee"], joints["ankle"])
            )
            push_up_tracker.update(elbow_angle, body_line_angle, knee_angle)

            show_angles(frame, elbow_angle, body_line_angle, knee_angle)


        show_progress(frame, push_up_tracker.reps, push_up_tracker.message, push_up_tracker.message_time)
        if push_up_tracker.message_time != last_spoken_time:
            speaker.speak(push_up_tracker.message)
            last_spoken_time = push_up_tracker.message_time
        cv2.imshow(WINDOW_NAME, frame)

        # waitKey also gives OpenCV time to redraw the window; without it the window stays blank.
        if cv2.waitKey(1) & 0xFF == ord(QUIT_KEY):
            break

    camera.release()
    cv2.destroyAllWindows()
    detector.close()
    print(push_up_tracker.summary())

# it only runs main directly from here, so importing it anywhere else won't start the webcam.
if __name__ == "__main__":
    main()

