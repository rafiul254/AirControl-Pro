# hud/overlay.py
import cv2

class HUDOverlay:
    def draw(self, frame, mode, gesture,
             finger_count, fps, emotion="neutral",
             auth_name="", theme_color=None):

        h, w = frame.shape[:2]
        color = theme_color or (160, 160, 160)

        # ── Main HUD Box ──
        cv2.rectangle(frame, (10, 10), (360, 140), (0,0,0), -1)
        cv2.rectangle(frame, (10, 10), (360, 140), color, 2)

        cv2.putText(frame, f"MODE    : {mode}",
                    (20, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.75, color, 2)
        cv2.putText(frame, f"GESTURE : {gesture}",
                    (20, 74), cv2.FONT_HERSHEY_SIMPLEX, 0.65,
                    (255,255,255), 1)
        cv2.putText(frame, f"EMOTION : {emotion.upper()}",
                    (20, 104), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 1)
        cv2.putText(frame, f"USER: {auth_name}   FPS: {fps:.0f}",
                    (20, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                    (180,180,180), 1)

        # ── Mode Bar ──
        modes   = ["MEDIA", "BROWSER", "PRESENT", "DRAW", "KEYBOARD"]
        bar_w   = w // len(modes)
        m_colors= {
            "MEDIA":    (0,200,120),
            "BROWSER":  (0,180,220),
            "PRESENT":  (180,80,220),
            "DRAW":     (220,80,180),
            "KEYBOARD": (80,200,80),
        }
        for i, m in enumerate(modes):
            c = m_colors.get(m, (60,60,60)) if m == mode else (40,40,40)
            cv2.rectangle(frame, (i*bar_w, h-38),
                          ((i+1)*bar_w, h), c, -1)
            cv2.putText(frame, m[:3],
                        (i*bar_w+8, h-12),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                        (255,255,255), 1)
        return frame
