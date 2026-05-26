import cv2
import numpy as np
import os
import time

class FaceAuth:
    def __init__(self, faces_dir="data/known_faces"):
        self.is_authorized   = False
        self.auth_name       = "Unknown"
        self.last_check_time = 0
        self.CHECK_INTERVAL  = 3.0       # 2→3 সেকেন্ড
        self.fail_count      = 0
        self.MAX_FAIL        = 3         # ৩ বার fail হলে তবে unauthorized

        self.detector   = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.label_names = {}
        self.trained     = False

        self._train(faces_dir)

    def _train(self, faces_dir):
        if not os.path.exists(faces_dir):
            os.makedirs(faces_dir)
            return

        faces, labels = [], []
        label_id = 0

        for fname in os.listdir(faces_dir):
            if not fname.lower().endswith((".jpg", ".png", ".jpeg")):
                continue

            img  = cv2.imread(os.path.join(faces_dir, fname))
            if img is None:
                continue

            gray     = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            detected = self.detector.detectMultiScale(
                gray, 1.1, 4, minSize=(50, 50))

            for (x, y, w, h) in detected:
                faces.append(gray[y:y+h, x:x+w])
                labels.append(label_id)

            name = os.path.splitext(fname)[0]
            self.label_names[label_id] = name
            label_id += 1
            print(f"✅ Loaded: {fname}")

        if faces:
            self.recognizer.train(faces, np.array(labels))
            self.trained = True
            print(f"✅ Face model ready! {len(self.label_names)} person(s)")

    def verify(self, frame):
        now = time.time()
        if now - self.last_check_time < self.CHECK_INTERVAL:
            return self.is_authorized, self.auth_name

        self.last_check_time = now

        if not self.trained:
            self.is_authorized = True
            self.auth_name     = "Guest"
            return True, "Guest"

        gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray  = cv2.equalizeHist(gray)
        faces = self.detector.detectMultiScale(
            gray, 1.1, 4, minSize=(60, 60))

        if len(faces) == 0:
            # Face দেখা যাচ্ছে না — আগের state রাখো
            return self.is_authorized, self.auth_name

        for (x, y, w, h) in faces:
            label, confidence = self.recognizer.predict(
                gray[y:y+h, x:x+w])

            if confidence < 85:       # threshold একটু বাড়ানো
                self.is_authorized = True
                self.auth_name     = self.label_names.get(label, "Unknown")
                self.fail_count    = 0
                return True, self.auth_name

        # Match হয়নি — fail count বাড়াও
        self.fail_count += 1
        if self.fail_count >= self.MAX_FAIL:
            self.is_authorized = False
            self.auth_name     = "Unknown"

        return self.is_authorized, self.auth_name

    def draw_auth_status(self, frame, authorized, name):
        h, w  = frame.shape[:2]
        color = (0, 200, 100) if authorized else (0, 0, 220)
        label = f"USER: {name}" if authorized else "UNAUTHORIZED"
        cv2.rectangle(frame, (0, h-36), (w, h), (0, 0, 0), -1)
        cv2.putText(frame, label, (12, h-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, color, 2)
        return frame
