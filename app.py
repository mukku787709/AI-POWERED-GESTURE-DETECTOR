import streamlit as st
import cv2
import mediapipe as mp
import pyautogui
import time
import numpy as np
from streamlit_webrtc import webrtc_streamer, WebRtcMode, RTCConfiguration
import av

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_drawing = mp.solutions.drawing_utils

# Function to detect gesture based on hand landmarks
def detect_gesture(landmarks):
    # Get finger tip and pip positions
    thumb_tip = landmarks[mp_hands.HandLandmark.THUMB_TIP]
    index_tip = landmarks[mp_hands.HandLandmark.INDEX_FINGER_TIP]
    middle_tip = landmarks[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
    ring_tip = landmarks[mp_hands.HandLandmark.RING_FINGER_TIP]
    pinky_tip = landmarks[mp_hands.HandLandmark.PINKY_TIP]

    thumb_pip = landmarks[mp_hands.HandLandmark.THUMB_IP]
    index_pip = landmarks[mp_hands.HandLandmark.INDEX_FINGER_PIP]
    middle_pip = landmarks[mp_hands.HandLandmark.MIDDLE_FINGER_PIP]
    ring_pip = landmarks[mp_hands.HandLandmark.RING_FINGER_PIP]
    pinky_pip = landmarks[mp_hands.HandLandmark.PINKY_PIP]

    # Check if fingers are up (tip y < pip y, assuming hand is upright)
    thumb_up = thumb_tip.y < thumb_pip.y
    index_up = index_tip.y < index_pip.y
    middle_up = middle_tip.y < middle_pip.y
    ring_up = ring_tip.y < ring_pip.y
    pinky_up = pinky_tip.y < pinky_pip.y

    # Gesture detection
    if thumb_up and index_up and middle_up and ring_up and pinky_up:
        return "open_hand"  # Scroll up
    elif not thumb_up and not index_up and not middle_up and not ring_up and not pinky_up:
        return "fist"  # Scroll down
    elif thumb_up and not index_up and not middle_up and not ring_up and not pinky_up:
        return "thumb_up"  # Like (space)
    elif not thumb_up and index_up and middle_up and not ring_up and not pinky_up:
        return "peace"  # Pause/Play
    elif not thumb_up and index_up and not middle_up and not ring_up and not pinky_up:
        return "point"  # Click
    else:
        return "unknown"

class VideoProcessor:
    def __init__(self):
        self.last_action_time = 0
        self.action_cooldown = 0.5  # seconds

    def recv(self, frame):
        img = frame.to_ndarray(format="bgr24")

        # Flip the frame horizontally for a later selfie-view display
        img = cv2.flip(img, 1)

        # Convert the BGR image to RGB
        rgb_frame = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # Process the frame with MediaPipe Hands
        results = hands.process(rgb_frame)

        gesture = "unknown"
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp_drawing.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                gesture = detect_gesture(hand_landmarks.landmark)

        # Perform action based on gesture
        current_time = time.time()
        if current_time - self.last_action_time > self.action_cooldown:
            if gesture == "open_hand":
                pyautogui.scroll(100)  # Scroll up
                self.last_action_time = current_time
            elif gesture == "fist":
                pyautogui.scroll(-100)  # Scroll down
                self.last_action_time = current_time
            elif gesture == "thumb_up":
                pyautogui.press('space')  # Like or pause/play on YouTube
                self.last_action_time = current_time
            elif gesture == "peace":
                pyautogui.press('space')  # Pause/Play
                self.last_action_time = current_time
            elif gesture == "point":
                pyautogui.click()  # Left click
                self.last_action_time = current_time

        # Display gesture on frame
        cv2.putText(img, f"Gesture: {gesture}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        return av.VideoFrame.from_ndarray(img, format="bgr24")

st.title("AI Powered Gesture Detector")

st.markdown("""
This app uses your webcam to detect hand gestures and perform actions on your computer.

**Supported Gestures:**
- **Open Hand**: Scroll up
- **Fist**: Scroll down
- **Thumb Up**: Press space (like/pause on YouTube)
- **Peace Sign**: Press space (pause/play)
- **Pointing Finger**: Left click

**Note:** Actions are performed on your system, so be careful!
""")

RTC_CONFIGURATION = RTCConfiguration({
    "iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]
})

webrtc_ctx = webrtc_streamer(
    key="gesture-detector",
    mode=WebRtcMode.SENDRECV,
    rtc_configuration=RTC_CONFIGURATION,
    video_processor_factory=VideoProcessor,
    media_stream_constraints={"video": True, "audio": False},
    async_processing=True,
)

if webrtc_ctx.state.playing:
    st.write("Gesture detection is active. Make gestures in front of your camera!")
else:
    st.write("Click 'START' to begin gesture detection.")
