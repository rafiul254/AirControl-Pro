# gesture_classifier.py
import time
from config import GESTURE_HOLD_TIME

class GestureClassifier:
    def __init__(self):
        self.current_gesture    = "NONE"
        self.gesture_start_time = None
        self.confirmed_gesture  = "NONE"

    def classify(self, finger_states, current_mode="NONE"):
        f = finger_states

        # ── Draw Mode এ থাকলে শুধু drawing gestures দেখো
        # mode switch সম্পূর্ণ বন্ধ!
        if current_mode == "DRAW":
            if f == [0, 1, 0, 0, 0]: return "DRAW_STROKE"   # ☝️ আঁকো
            if f == [0, 0, 0, 0, 0]: return "FIST"           # ✊ Erase
            if f == [1, 1, 1, 1, 1]: return "OPEN_PALM"      # ✋ Clear
            if f == [1, 0, 0, 0, 1]: return "EXIT_DRAW"      # 🤙 Draw থেকে বের হও
            return "DRAW_IDLE"   # বাকি সব = শুধু stroke বন্ধ, mode না

        # ── অন্য Mode এ Mode Switch Gestures ──
        if f == [0, 1, 1, 0, 0]: return "SWITCH_MEDIA"
        if f == [1, 0, 0, 0, 1]: return "SWITCH_SYSTEM"
        if f == [0, 1, 1, 1, 0]: return "SWITCH_DRAW"

        # Universal
        if f == [0, 0, 0, 0, 0]: return "FIST"
        if f == [1, 1, 1, 1, 1]: return "OPEN_PALM"

        # Media
        if f == [1, 1, 0, 0, 0]: return "VOLUME_CONTROL"
        if f == [0, 0, 0, 0, 1]: return "PINKY_UP"

        # System
        if f == [0, 1, 1, 1, 0]: return "THREE_FINGERS"

        return "UNKNOWN"

    def get_stable_gesture(self, gesture_name):
        if gesture_name != self.current_gesture:
            self.current_gesture    = gesture_name
            self.gesture_start_time = time.time()
        else:
            held_time = time.time() - self.gesture_start_time
            if held_time >= GESTURE_HOLD_TIME:
                self.confirmed_gesture = gesture_name
        return self.confirmed_gesture
