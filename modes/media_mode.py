# modes/media_mode.py
import math
import pyautogui
import numpy as np
import subprocess

class MediaMode:
    def __init__(self):
        self.volume_method = None
        self._setup_volume()

    def _setup_volume(self):
        # Method 1: pycaw নতুন API
        try:
            from pycaw.api.endpointvolume import IAudioEndpointVolume
            from pycaw.utils import AudioUtilities
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL

            devices   = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            self.volume_ctrl = cast(interface, POINTER(IAudioEndpointVolume))
            vol_range        = self.volume_ctrl.GetVolumeRange()
            self.min_vol     = vol_range[0]
            self.max_vol     = vol_range[1]
            self.volume_method = "pycaw_new"
            print("✅ Volume: pycaw new API")
            return
        except Exception:
            pass

        # Method 2: pycaw পুরনো API
        try:
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL

            devices   = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            self.volume_ctrl = cast(interface, POINTER(IAudioEndpointVolume))
            vol_range        = self.volume_ctrl.GetVolumeRange()
            self.min_vol     = vol_range[0]
            self.max_vol     = vol_range[1]
            self.volume_method = "pycaw_old"
            print("✅ Volume: pycaw old API")
            return
        except Exception:
            pass

        # Method 3: Windows nircmd (fallback)
        self.volume_method = "pyautogui"
        self.min_vol       = 0
        self.max_vol       = 100
        print("⚠️ Volume: pyautogui fallback (keyboard keys)")

    def _set_volume(self, percent):
        percent = max(0, min(100, int(percent)))

        if self.volume_method in ("pycaw_new", "pycaw_old"):
            try:
                vol = np.interp(percent, [0,100],
                                [self.min_vol, self.max_vol])
                self.volume_ctrl.SetMasterVolumeLevel(float(vol), None)
                return
            except Exception:
                pass

        # Fallback: keyboard volume keys
        if percent > 50:
            pyautogui.press("volumeup", presses=2)
        else:
            pyautogui.press("volumedown", presses=2)

    def handle(self, gesture, landmarks, frame_w, frame_h):
        action = "—"

        if gesture == "VOLUME_CONTROL":
            thumb = landmarks[4]
            index = landmarks[8]
            dist  = math.hypot(
                (thumb.x - index.x) * frame_w,
                (thumb.y - index.y) * frame_h
            )
            vol_percent = int(np.interp(dist, [20, 200], [0, 100]))
            self._set_volume(vol_percent)
            action = f"🔊 Volume: {vol_percent}%"

        elif gesture == "OPEN_PALM":
            pyautogui.press("playpause")
            action = "⏯️ Play/Pause"

        elif gesture == "PINKY_UP":
            pyautogui.hotkey("ctrl", "right")
            action = "⏭️ Next Track"

        elif gesture == "FIST":
            pyautogui.hotkey("ctrl", "left")
            action = "⏮️ Prev Track"

        return action
