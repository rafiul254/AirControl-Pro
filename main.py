import cv2
import time
import threading
import webbrowser

from config import *
from gesture_detector import GestureDetector
from gesture_classifier import GestureClassifier
from utils.finger_counter import FingerCounter
from hud.overlay import HUDOverlay
from auth.face_auth import FaceAuth
from ai.emotion_detector import EmotionDetector
from ai.custom_gesture_ai import CustomGestureAI
from voice.voice_engine import VoiceEngine
from modes.media_mode import MediaMode
from modes.system_mode import SystemMode
from modes.draw_mode import DrawMode

WINDOW_NAME = "Ultimate AirControl Pro"

recording_ui       = ""
is_recording_input = False

def ask_gesture_name(gesture_ai):
    global recording_ui, is_recording_input
    name = input("✏️ Gesture নাম দাও: ").strip()
    if name:
        gesture_ai.start_recording(name)
        recording_ui = f"🔴 Recording '{name}'..."
    is_recording_input = False

def main():
    global recording_ui, is_recording_input

    cap = cv2.VideoCapture(CAMERA_ID)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)

    if not cap.isOpened():
        print("❌ Camera খুলতে পারছে না!")
        return

    detector    = GestureDetector(1, 0.5, 0.5)
    classifier  = GestureClassifier()
    finger_ctr  = FingerCounter()
    hud         = HUDOverlay()
    face_auth   = FaceAuth()
    emotion_det = EmotionDetector()
    gesture_ai  = CustomGestureAI()
    voice       = VoiceEngine()
    voice.start()

    media_mode  = MediaMode()
    system_mode = SystemMode()
    draw_mode   = DrawMode()

    current_mode     = "NONE"
    last_action      = ""
    prev_time        = time.time()
    gesture_buffer   = []
    last_mode_switch = 0
    SWITCH_COOLDOWN  = 1.5
    is_fullscreen    = False

    authorized  = False
    auth_name   = "Unknown"
    emotion     = "neutral"
    theme_color = (160, 160, 160)

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, 960, 540)

    print("✅ Ultimate AirControl Pro চালু!")
    print("📌 Q=quit | R=gesture record | T=train AI | F=fullscreen")

    while True:
        ret, frame = cap.read()
        if not ret or frame is None:
            continue

        frame = cv2.flip(frame, 1)
        h, w  = frame.shape[:2]

        authorized, auth_name = face_auth.verify(frame)

        if not authorized and face_auth.trained:
            overlay = frame.copy()
            cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 0), -1)
            frame = cv2.addWeighted(frame, 0.4, overlay, 0.6, 0)
            cv2.putText(frame, "UNAUTHORIZED",
                        (w//2 - 130, h//2 - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 220), 3)
            cv2.putText(frame, "Show your face to unlock",
                        (w//2 - 170, h//2 + 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.75, (200, 200, 200), 2)
            cv2.imshow(WINDOW_NAME, frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            continue

        emotion     = emotion_det.analyze(frame)
        theme       = emotion_det.get_theme(emotion)
        theme_color = theme["hud"]

        voice_cmd = voice.get_command()
        if voice_cmd:
            if voice_cmd == "SWITCH_MEDIA":
                current_mode = "MEDIA"
                last_action  = "🎵 Media Mode (Voice)"
            elif voice_cmd == "SWITCH_DRAW":
                current_mode = "DRAW"
                draw_mode.reset()
                last_action  = "🎨 Draw Mode (Voice)"
            elif voice_cmd == "SWITCH_SYSTEM":
                current_mode = "SYSTEM"
                last_action  = "🖥️ System Mode (Voice)"
            elif voice_cmd == "OPEN_YOUTUBE":
                webbrowser.open("https://youtube.com")
                last_action  = "🌐 YouTube খুলছে..."
            elif voice_cmd == "ACTION_SCREENSHOT":
                import pyautogui
                pyautogui.screenshot().save("screenshot.png")
                last_action  = "📸 Screenshot Saved"
            elif voice_cmd == "ACTION_CLEAR_CANVAS":
                draw_mode.reset()
                last_action  = "🗑️ Canvas Cleared"

        hands, frame = detector.detect(frame)

        gesture_name = "NONE"
        finger_count = 0

        if hands:
            landmarks, hand_label = hands[0]
            finger_states = finger_ctr.get_finger_states(landmarks, hand_label)
            finger_count  = sum(finger_states)
            raw_gesture   = classifier.classify(finger_states, current_mode)

            if gesture_ai.is_recording:
                done, remaining = gesture_ai.add_sample(landmarks)
                if not done:
                    recording_ui = (f"🔴 RECORDING"
                                    f" '{gesture_ai.record_name}'"
                                    f" — {remaining} left")
                else:
                    recording_ui = (f"✅ '{gesture_ai.record_name}'"
                                    f" saved! Press T to train.")

            gesture_buffer.append(raw_gesture)
            if len(gesture_buffer) > 5:
                gesture_buffer.pop(0)
            stable = max(set(gesture_buffer), key=gesture_buffer.count)

            ai_label, ai_conf = gesture_ai.predict(landmarks)
            if ai_label:
                cv2.putText(frame,
                            f"AI: {ai_label} ({ai_conf:.0%})",
                            (w - 230, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.65,
                            (0, 220, 180), 2)

            now = time.time()

            if stable == "EXIT_DRAW":
                current_mode = "NONE"
                draw_mode.stop_stroke()
                last_action  = "✋ Draw Mode বন্ধ"
                gesture_name = "EXIT_DRAW"

            elif current_mode == "DRAW":
                gesture_name       = stable
                frame, last_action = draw_mode.handle(stable, landmarks, frame)

            elif stable in ("SWITCH_MEDIA", "SWITCH_SYSTEM", "SWITCH_DRAW"):
                if (now - last_mode_switch) > SWITCH_COOLDOWN:
                    if stable == "SWITCH_MEDIA":
                        current_mode = "MEDIA"
                        last_action  = "🎵 Media Mode"
                    elif stable == "SWITCH_SYSTEM":
                        current_mode = "SYSTEM"
                        last_action  = "🖥️ System Mode"
                    elif stable == "SWITCH_DRAW":
                        current_mode = "DRAW"
                        draw_mode.reset()
                        last_action  = "🎨 Draw Mode ON"
                    last_mode_switch = now
                    gesture_name = stable

            else:
                confirmed    = classifier.get_stable_gesture(stable)
                gesture_name = confirmed
                if current_mode == "MEDIA":
                    r = media_mode.handle(confirmed, landmarks, w, h)
                    if r:
                        last_action = r
                elif current_mode == "SYSTEM":
                    r = system_mode.handle(confirmed, landmarks, w, h)
                    if r:
                        last_action = r

        else:
            if current_mode == "DRAW":
                draw_mode.stop_stroke()
            gesture_buffer.clear()
            gesture_name = "NONE"

        curr_time = time.time()
        fps       = 1 / (curr_time - prev_time + 1e-5)
        prev_time = curr_time

        frame = hud.draw(
            frame, current_mode, gesture_name,
            finger_count, fps, emotion,
            auth_name, theme_color)

        if last_action:
            cv2.putText(frame, last_action,
                        (10, h - 55),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.65,
                        (0, 255, 255), 2)

        if recording_ui:
            cv2.putText(frame, recording_ui,
                        (w//2 - 200, 55),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                        (0, 80, 255), 2)

        cv2.imshow(WINDOW_NAME, frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):
            break

        elif key == ord('f'):
            is_fullscreen = not is_fullscreen
            prop = (cv2.WINDOW_FULLSCREEN if is_fullscreen
                    else cv2.WINDOW_NORMAL)
            cv2.setWindowProperty(
                WINDOW_NAME, cv2.WND_PROP_FULLSCREEN, prop)
            if not is_fullscreen:
                cv2.resizeWindow(WINDOW_NAME, 960, 540)

        elif key == ord('r') and not is_recording_input:
            is_recording_input = True
            t = threading.Thread(
                target=ask_gesture_name,
                args=(gesture_ai,),
                daemon=True)
            t.start()

        elif key == ord('t') and not gesture_ai.is_recording:
            success      = gesture_ai.train()
            recording_ui = ("✅ AI Training Done!"
                            if success
                            else "⚠️ কমপক্ষে ২টা gesture record করো!")

    voice.stop()
    cap.release()
    cv2.destroyAllWindows()
    print("👋 AirControl Pro বন্ধ হয়েছে।")

if __name__ == "__main__":
    main()
