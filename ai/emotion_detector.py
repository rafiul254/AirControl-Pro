import cv2
import time

class EmotionDetector:
    def __init__(self):
        self.current_emotion = "neutral"
        self.last_check      = 0
        self.CHECK_INTERVAL  = 2.5
        self.history         = []
        self.HISTORY_SIZE    = 6

        self.face_cascade  = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.smile_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_smile.xml')
        self.eye_cascade   = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml')

        self.THEMES = {
            "happy":     {"hud": (0, 220, 120),  "label": "Happy 😊"},
            "neutral":   {"hud": (160, 160, 160), "label": "Neutral 😐"},
            "focused":   {"hud": (0, 200, 255),   "label": "Focused 🎯"},
            "surprised": {"hud": (0, 200, 255),   "label": "Surprised 😮"},
            "tired":     {"hud": (130, 100, 200), "label": "Tired 😴"},
        }

    def _classify(self, face_gray, fw, fh):
        upper = face_gray[0 : fh // 2]
        lower = face_gray[fh // 2 :]

        eyes = self.eye_cascade.detectMultiScale(
            upper, 1.1, 6, minSize=(fw // 8, fh // 10))

        smiles = self.smile_cascade.detectMultiScale(
            lower, 1.6, 35, minSize=(fw // 5, fh // 10))

        eye_count   = len(eyes)
        smile_found = len(smiles) > 0

        if smile_found and eye_count >= 2:
            return "happy"
        elif smile_found and eye_count == 1:
            return "happy"
        elif eye_count == 0:
            return "tired"
        elif eye_count >= 2 and not smile_found:
            h_ratio = fh / fw if fw > 0 else 1.0
            if h_ratio > 1.3:
                return "surprised"
            return "focused"
        else:
            return "neutral"

    def analyze(self, frame):
        now = time.time()
        if now - self.last_check < self.CHECK_INTERVAL:
            return self.current_emotion

        self.last_check = now
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.equalizeHist(gray)

            faces = self.face_cascade.detectMultiScale(
                gray, 1.1, 5, minSize=(80, 80))

            if len(faces) == 0:
                detected = self.current_emotion
            else:
                x, y, w, h = faces[0]
                face_gray  = gray[y:y+h, x:x+w]
                detected   = self._classify(face_gray, w, h)

            self.history.append(detected)
            if len(self.history) > self.HISTORY_SIZE:
                self.history.pop(0)

            self.current_emotion = max(
                set(self.history), key=self.history.count)

        except Exception:
            pass

        return self.current_emotion

    def get_theme(self, emotion=None):
        e = emotion or self.current_emotion
        return self.THEMES.get(e, self.THEMES["neutral"])
