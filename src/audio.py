"""Audio cues: says teh feedback out loud since you cannot watch the screen usually while doing pushups."""

import shutil
import subprocess


class Speaker:
    """Says the feedback with computer's built in voice (macOS "say" command)."""

    def __init__(self):
        # 'say' only works on mac so for other systems the audio will be off.
       # if I didn't turn it off, it would crash so by turning it off the application
       # still works
    
        self._say_command = shutil.which("say")
        if self._say_command is None:
            print("Audio cues need macOS's 'say' command; continuing without sound.")
        self._current_speech = None

    def speak(self, text):
        """Start saying the text in the background and return immediately."""
        if self._say_command is None or not text:
            return
        # If the last message is still being said, cut it off so the voice never falls behind the reps.
        if self._current_speech is not None and self._current_speech.poll() is None:
            self._current_speech.terminate()
        # Popen starts the voice as a separate process, so the video keeps running while it talks.
        self._current_speech = subprocess.Popen([self._say_command, text])


