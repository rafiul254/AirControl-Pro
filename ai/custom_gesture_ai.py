# ai/custom_gesture_ai.py
import json, os, time
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib

class CustomGestureAI:
    def __init__(self,
                 samples_path="data/gesture_samples.json",
                 model_path="data/gesture_model.pkl"):

        self.samples_path  = samples_path
        self.model_path    = model_path
        self.model         = None
        self.label_encoder = LabelEncoder()
        self.samples       = self._load_samples()
        self.is_recording  = False
        self.record_name   = ""
        self.record_buffer = []
        self.RECORD_COUNT  = 50  # প্রতি gesture 50 sample নেবে

        self._load_model()

    def _load_samples(self):
        if os.path.exists(self.samples_path):
            with open(self.samples_path) as f:
                return json.load(f)
        return {}

    def _save_samples(self):
        os.makedirs("data", exist_ok=True)
        with open(self.samples_path, "w") as f:
            json.dump(self.samples, f)

    def _landmarks_to_features(self, landmarks):
        """
        21টা landmark → 42টা feature (x, y normalized)
        wrist কে origin ধরে relative position নেই।
        """
        wrist = landmarks[0]
        feats = []
        for lm in landmarks:
            feats.append(lm.x - wrist.x)
            feats.append(lm.y - wrist.y)
        return feats

    # ── Recording ──────────────────────────────
    def start_recording(self, gesture_name):
        self.is_recording  = True
        self.record_name   = gesture_name
        self.record_buffer = []
        print(f"🔴 Recording '{gesture_name}'... {self.RECORD_COUNT} samples")

    def add_sample(self, landmarks):
        if not self.is_recording:
            return False, 0

        feats = self._landmarks_to_features(landmarks)
        self.record_buffer.append(feats)
        remaining = self.RECORD_COUNT - len(self.record_buffer)

        if len(self.record_buffer) >= self.RECORD_COUNT:
            self._finish_recording()
            return True, 0   # done

        return False, remaining

    def _finish_recording(self):
        name = self.record_name
        if name not in self.samples:
            self.samples[name] = []
        self.samples[name].extend(self.record_buffer)
        self._save_samples()
        self.is_recording = False
        print(f"✅ '{name}' saved! Total gestures: {list(self.samples.keys())}")

    # ── Training ───────────────────────────────
    def train(self):
        if len(self.samples) < 2:
            print("⚠️ কমপক্ষে 2টা gesture record করো!")
            return False

        X, y = [], []
        for label, samples in self.samples.items():
            for s in samples:
                X.append(s)
                y.append(label)

        y_enc = self.label_encoder.fit_transform(y)
        self.model = RandomForestClassifier(
            n_estimators=100, random_state=42)
        self.model.fit(X, y_enc)

        os.makedirs("data", exist_ok=True)
        joblib.dump((self.model, self.label_encoder), self.model_path)
        print(f"✅ Model trained! Gestures: {list(self.samples.keys())}")
        return True

    def _load_model(self):
        if os.path.exists(self.model_path):
            self.model, self.label_encoder = joblib.load(self.model_path)
            print("✅ Trained model loaded!")

    # ── Prediction ─────────────────────────────
    def predict(self, landmarks):
        if not self.model:
            return None, 0.0

        feats      = self._landmarks_to_features(landmarks)
        proba      = self.model.predict_proba([feats])[0]
        best_idx   = np.argmax(proba)
        confidence = proba[best_idx]

        if confidence < 0.70:   # 70% এর কম হলে ignore
            return None, confidence

        label = self.label_encoder.inverse_transform([best_idx])[0]
        return label, confidence
