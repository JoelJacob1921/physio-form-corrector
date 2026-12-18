# Physio Form Corrector

A tool that uses your webcam to check your push-up form and give you feedback in real time, out loud.

## The Problem

A lot of people who try to better their lives start at home, on the floor, doing push-ups hoping to get stronger. Often times, the form is shakey, and often isn't done properly which can result in injury, or inefficient results. If there was a application I could easily get like this for common exercises I would probably use it. Form is probably the most important aspect that affects how efficiently one gets their results and if I can help make that even a little bit easier for someone, I would be overjoyed.

## MVP scope

The first version covers one exercise, the push-up, filmed from the side:

- Live webcam feed with a skeleton overlay
- Elbow, body-line (hips), and knee angle calculation
- Rep counting (half reps don't count)
- Feedback when your hips or knees are out of position
- Summary of reps and form at the end of a set

## How It Works

The app finds 33 points on your body with MediaPipe Pose and uses the side of your body facing the camera to measure three angles:

- **Elbow** (shoulder -> elbow -> wrist): how low you went
- **Body line** (shoulder -> hip -> ankle): if your hips are out of line
- **Knee** (hip -> knee -> ankle): if your legs are straight

The angles are averaged over the last few frames so the jitter doesn't count fake reps. A push-up is tracked in stages: Stage 1. arms locked out at the top -> arms bend, Stage 2. elbow gets below 90 degrees, Stage 3. Arms locked out again = 1 rep. If you don't go low enough it says "Go lower" and doesn't count it. If your hips or knees are off, the rep still counts but gets flagged, and it tells you what to fix on screen and out loud. When you press `q`, it prints a summary of your set.

![System diagram](docs/system_diagram.png)

| File | What it does |
|---|---|
| `src/main.py` | Webcam loop, draws everything on screen, connects all the parts |
| `src/pose.py` | Finds the body with MediaPipe and draws the skeleton |
| `src/angles.py` | Angle math and smoothing |
| `src/feedback.py` | Push-up stages, rep counting, form flags, summary |
| `src/config.py` | All the angle thresholds in one place |
| `src/audio.py` | Says the feedback out loud with the Mac voice |
| `tests/` | Tests for the angle math and rep counting |

## Tech stack

- **Language:** Python 3.9
- **Libraries:** OpenCV, MediaPipe Pose, NumPy, pytest
- **External tools:** macOS `say` command for the audio cues
- **Data storage:** none (the pose model file is in `models/`)

## Setup

Requires Python 3.9+ (tested on macOS, Apple Silicon).

```bash
git clone https://github.com/JoelJacob1921/physio-form-corrector.git
cd physio-form-corrector
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install --no-compile -r requirements.txt
```

On Windows, use `python` instead of `python3` and activate with `.venv\Scripts\activate` instead of `source .venv/bin/activate`. The other commands are the same.

> `--no-compile` is needed because MediaPipe 1.2.3 ships with a typo in one of its own internal test files, which crashes pip's compile step. Skipping that step is safe; Python compiles the files it actually uses on first run.

The pose model (`models/pose_landmarker_full.task`, about 9 MB) is already included in the repo, so there's nothing extra to download. It's Google's MediaPipe Pose Landmarker "full" model, from https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker.

## Usage

When the virtual environment is active, run from the repo root:

```bash
python src/main.py
```

Put your laptop on the floor about 5 feet away so it sees you from the side with your whole body in frame, then do push-ups. Click the window and press `q` to quit.

**Input:** your webcam.

**Output while you work out:** a skeleton on your body, your joint angles, a big rep counter, and feedback in the middle of the screen. The Mac also says it out loud ("1", "2", "Go lower", "3. Fix YO BUTT TWIN").

**Output when you press `q`:**

```
Set complete: 10 reps (7 with good form)
  - Fix YO BUTT TWIN: 3 rep(s)
```

> On the first run, your computer may ask for camera permission. Click **Allow**, then run the command again. (macOS: System Settings → Privacy & Security → Camera. Windows: Settings → Privacy & security → Camera.)
>
> If you have an iPhone nearby, macOS may list it as a camera too. If the wrong camera opens, change `CAMERA_INDEX` at the top of `src/main.py`.
>
> Audio only works on macOS. On other computers the app still runs, just without sound.

To run the tests:

```bash
pytest
```

## Roadmap

- [x] Set up the repo and environment
- [x] Get the webcam feed on screen
- [x] Detect the person and draw landmarks on the body
- [x] Write and test the angle calculation
- [x] Smooth the angles with a moving average
- [x] Rep counting (needs full depth to count)
- [x] Feedback like "Go lower" or hips/knees out of position
- [x] Summary at the end of a set
- [x] Audio cues (Schedule feature, built on the `audio-cues` branch)
- [ ] Only count reps when the body is actually in push-up position
- [ ] Have a physical therapist check the angle thresholds
- [ ] Add a second exercise (lateral raise or lunge)
- [ ] Save session history and track progress
- [ ] Use my own recorded voice clips instead of the computer voice

## Diagrams

- System diagram: shown in How It Works above
- [Eisenhower Matrix (PDF)](docs/eisenhower_matrix.pdf)

## Changes from the original plan

- Switched the MVP exercise from squats to push-ups. I'm more comfortable recording myself doing push-ups. The only thing that changes is the scope of the joints (elbow and shoulder-hip-ankle angles instead of knee and back angles).
- Smoothed the angles instead of the landmarks. It's simpler (3 numbers instead of 33 points) and fixes the same jitter problem.
- Changed the thresholds after testing. My arm only read about 155° when fully locked out, so "locked out" is 150° instead of 160°.
- The setup check turned into picking the side of the body facing the camera and showing "No person detected." The summary prints in the terminal instead of on its own screen.

## How I Built This

I've always been really interested in physical therapy and I wanted to make something where I could expand my horizons on the capabilities of combining technical aspects and real world needs. I originally had this idea but never got the chance to build it. After watching multiple youtube videos of similar ideas (mainly squats), I decided I could make this for push-ups since many, including me when I was younger, didn't have correct form. I studied MediaPipe Pose and OpenCV, looking into how I can integrate them to fit my needs. I definitely had a lot of fun making this, with my next step being adding my own audio cues. I hope to eventually expand this to something more technical like shooting a basketball. 

## Demo

[Video walkthrough](https://studio.youtube.com/video/lQcoPN_wQL0/edit)
