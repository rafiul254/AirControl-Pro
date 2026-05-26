# modes/system_mode.py
import pyautogui
import subprocess
import screen_brightness_control as sbc
import numpy as np
import math

class SystemMode:
    def handle(self, gesture, landmarks, frame_w, frame_h):
        action = "—"

        if gesture == "OPEN_PALM":
            # Screenshot নাও
            screenshot = pyautogui.screenshot()
            screenshot.save("screenshot.png")
            action = "📸 Screenshot Saved!"

        elif gesture == "VOLUME_CONTROL":
            # Thumb-Index দূরত্ব = Brightness
            thumb = landmarks[4]
            index = landmarks[8]
            dist = math.hypot(
                (thumb.x - index.x) * frame_w,
                (thumb.y - index.y) * frame_h
            )
            brightness = int(np.interp(dist, [20, 200], [0, 100]))
            sbc.set_brightness(brightness)
            action = f"☀️ Brightness: {brightness}%"

        elif gesture == "FIST":
            pyautogui.hotkey("alt", "tab")
            action = "🔄 App Switch"

        elif gesture == "THREE_FINGERS":
            pyautogui.hotkey("win", "d")
            action = "🖥️ Show Desktop"

        return action
