# voice/voice_engine.py
import speech_recognition as sr
import threading

class VoiceEngine:
    def __init__(self):
        self.recognizer  = sr.Recognizer()
        self.last_command = ""
        self.is_listening = False
        self._thread      = None

        # Voice → Action mapping
        self.COMMANDS = {
            "media":        "SWITCH_MEDIA",
            "draw":         "SWITCH_DRAW",
            "system":       "SWITCH_SYSTEM",
            "screenshot":   "ACTION_SCREENSHOT",
            "clear":        "ACTION_CLEAR_CANVAS",
            "youtube":      "OPEN_YOUTUBE",
            "stop":         "ACTION_STOP",
        }

    def start(self):
        if not self.is_listening:
            self.is_listening = True
            self._thread = threading.Thread(
                target=self._listen_loop, daemon=True)
            self._thread.start()
            print("🎤 Voice engine চালু!")

    def _listen_loop(self):
        with sr.Microphone() as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            while self.is_listening:
                try:
                    audio = self.recognizer.listen(
                        source, timeout=3, phrase_time_limit=3)
                    text  = self.recognizer.recognize_google(
                        audio, language="en-US").lower()
                    print(f"🎤 Heard: '{text}'")

                    for keyword, action in self.COMMANDS.items():
                        if keyword in text:
                            self.last_command = action
                            break
                except Exception:
                    pass

    def get_command(self):
        cmd = self.last_command
        self.last_command = ""   # একবার পড়লে clear
        return cmd

    def stop(self):
        self.is_listening = False
