# config.py

# Camera
CAMERA_ID = 0
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
FPS = 30

# Hand Detection
MAX_HANDS = 2
DETECTION_CONFIDENCE = 0.8
TRACKING_CONFIDENCE = 0.8

# Gesture Hold Time (seconds) - কতক্ষণ ধরলে activate হবে
GESTURE_HOLD_TIME = 0.8

# Mode Activation Gestures
MODE_GESTURES = {
    "MEDIA":  [0, 1, 1, 0, 0],   # ✌️ Peace
    "SYSTEM": [1, 0, 0, 0, 1],   # 🤙 Hang loose
    "DRAW":   [0, 1, 0, 0, 0],   # ☝️ 1 finger
}

# Colors (BGR format)
COLOR_GREEN  = (0, 255, 0)
COLOR_YELLOW = (0, 255, 255)
COLOR_RED    = (0, 0, 255)
COLOR_WHITE  = (255, 255, 255)
COLOR_BLACK  = (0, 0, 0)
COLOR_CYAN   = (255, 255, 0)

# Mode Colors
MODE_COLORS = {
    "MEDIA":  (0, 255, 150),
    "SYSTEM": (0, 150, 255),
    "DRAW":   (255, 100, 255),
    "NONE":   (200, 200, 200),
}
