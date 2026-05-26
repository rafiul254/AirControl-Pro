import cv2
import mediapipe as mp
import urllib.request
import os
import numpy as np

class GestureDetector:
    def __init__(self, max_hands=1, detection_conf=0.5, tracking_conf=0.5):
        model_path = "hand_landmarker.task"
        if not os.path.exists(model_path):
            print("⬇️ Model download হচ্ছে...")
            urllib.request.urlretrieve(
                "https://storage.googleapis.com/mediapipe-models/"
                "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
                model_path)
            print("✅ Done!")

        from mediapipe.tasks import python as mp_python
        from mediapipe.tasks.python import vision

        base_options = mp_python.BaseOptions(model_asset_path=model_path)
        options      = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=max_hands,
            min_hand_detection_confidence=detection_conf,
            min_hand_presence_confidence=detection_conf,
            min_tracking_confidence=tracking_conf,
            running_mode=vision.RunningMode.IMAGE)
        self.detector = vision.HandLandmarker.create_from_options(options)

        self.HAND_CONNECTIONS = [
            (0,1),(1,2),(2,3),(3,4),
            (0,5),(5,6),(6,7),(7,8),
            (5,9),(9,10),(10,11),(11,12),
            (9,13),(13,14),(14,15),(15,16),
            (13,17),(17,18),(18,19),(19,20),
            (0,17)
        ]

    def enhance_frame(self, frame):
        frame = cv2.convertScaleAbs(frame, alpha=1.5, beta=25)
        frame = cv2.GaussianBlur(frame, (3, 3), 0)
        return frame

    def detect(self, frame):
        h, w     = frame.shape[:2]
        enhanced = self.enhance_frame(frame.copy())
        rgb      = cv2.cvtColor(enhanced, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        results  = self.detector.detect(mp_image)

        detected_hands = []

        if results.hand_landmarks:
            for i, hand_landmarks in enumerate(results.hand_landmarks):
                label = "Right"
                if results.handedness and i < len(results.handedness):
                    label = results.handedness[i][0].display_name

                detected_hands.append((hand_landmarks, label))

                pts = [(int(lm.x * w), int(lm.y * h))
                       for lm in hand_landmarks]

                for start, end in self.HAND_CONNECTIONS:
                    cv2.line(frame, pts[start], pts[end],
                             (0, 200, 255), 2, cv2.LINE_AA)

                for cx, cy in pts:
                    cv2.circle(frame, (cx, cy), 5, (0, 255, 0), -1)

        return detected_hands, frame
