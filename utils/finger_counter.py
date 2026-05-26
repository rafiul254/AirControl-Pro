# utils/finger_counter.py

class FingerCounter:
    FINGER_TIPS = [8, 12, 16, 20]
    FINGER_PIPS = [6, 10, 14, 18]

    def get_finger_states(self, landmarks, hand_label="Right"):
        fingers = []

        # Thumb
        if hand_label == "Right":
            thumb_up = landmarks[4].x < landmarks[3].x
        else:
            thumb_up = landmarks[4].x > landmarks[3].x
        fingers.append(1 if thumb_up else 0)

        # আঙুল — threshold একদম কমিয়ে দাও
        for tip, pip in zip(self.FINGER_TIPS, self.FINGER_PIPS):
            if landmarks[tip].y < landmarks[pip].y - 0.01:  # 0.02 থেকে 0.01
                fingers.append(1)
            else:
                fingers.append(0)

        return fingers

    def count_fingers(self, landmarks, hand_label="Right"):
        return sum(self.get_finger_states(landmarks, hand_label))
