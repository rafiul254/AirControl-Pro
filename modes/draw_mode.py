# modes/draw_mode.py
import cv2
import numpy as np

class DrawMode:
    def __init__(self):
        self.canvas    = None
        self.prev_x    = None
        self.prev_y    = None
        self.draw_color = (255, 100, 255)
        self.brush_size = 6

        # Smoothing buffer
        self.smooth_x = []
        self.smooth_y = []
        self.SMOOTH_WINDOW = 5   # কতটা average করবে

        # Tolerance — ছোট কাঁপুনি ignore করবে
        self.MIN_MOVE_DIST = 4   # pixels

    def init_canvas(self, h, w):
        if self.canvas is None:
            self.canvas = np.zeros((h, w, 3), dtype=np.uint8)

    def reset(self):
        """Mode switch হলে canvas clear"""
        self.canvas = None
        self.stop_stroke()

    def stop_stroke(self):
        """হাত সরে গেলে stroke বন্ধ করো"""
        self.prev_x = None
        self.prev_y = None
        self.smooth_x.clear()
        self.smooth_y.clear()

    def _get_smooth_point(self, x, y):
        """
        শেষ কয়েকটা point-এর average নিয়ে
        smooth position বের করে।
        """
        self.smooth_x.append(x)
        self.smooth_y.append(y)

        if len(self.smooth_x) > self.SMOOTH_WINDOW:
            self.smooth_x.pop(0)
            self.smooth_y.pop(0)

        sx = int(sum(self.smooth_x) / len(self.smooth_x))
        sy = int(sum(self.smooth_y) / len(self.smooth_y))
        return sx, sy

    def handle(self, gesture, landmarks, frame):
        h, w = frame.shape[:2]
        self.init_canvas(h, w)
        action = "—"

        index_tip = landmarks[8]
        raw_x = int(index_tip.x * w)
        raw_y = int(index_tip.y * h)

        if gesture == "DRAW_STROKE":
            # Smooth position নাও
            cx, cy = self._get_smooth_point(raw_x, raw_y)

            # Visual cursor দেখাও সবসময়
            cv2.circle(frame, (cx, cy), self.brush_size + 2,
                       self.draw_color, 2)

            if self.prev_x is not None and self.prev_y is not None:
                # ছোট কাঁপুনি ignore করো
                dist = np.hypot(cx - self.prev_x, cy - self.prev_y)
                if dist >= self.MIN_MOVE_DIST:
                    cv2.line(self.canvas,
                             (self.prev_x, self.prev_y),
                             (cx, cy),
                             self.draw_color,
                             self.brush_size,
                             lineType=cv2.LINE_AA)  # Anti-aliased = smooth line
                    self.prev_x, self.prev_y = cx, cy
            else:
                self.prev_x, self.prev_y = cx, cy

            action = "✏️ Drawing..."

        elif gesture == "FIST":
            cx, cy = raw_x, raw_y
            cv2.circle(self.canvas, (cx, cy), 25, (0, 0, 0), -1)
            self.stop_stroke()
            # Eraser cursor
            cv2.circle(frame, (cx, cy), 25, (0, 0, 255), 2)
            action = "🗑️ Erasing"

        elif gesture == "OPEN_PALM":
            self.canvas = np.zeros((h, w, 3), dtype=np.uint8)
            self.stop_stroke()
            action = "🗑️ Canvas Cleared"

        else:
            # অন্য gesture হলে stroke বন্ধ করো
            # কিন্তু canvas রাখো!
            self.stop_stroke()

        # Canvas + Camera blend
        frame = cv2.addWeighted(frame, 1.0, self.canvas, 0.7, 0)
        return frame, action
