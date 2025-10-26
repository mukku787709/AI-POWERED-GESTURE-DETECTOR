import cv2
import mediapipe as mp
import pyautogui
import time

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_drawing = mp.solutions.drawing_utils

# Initialize webcam (try different indices if 0 doesn't work)
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    cap = cv2.VideoCapture(1)
if not cap.isOpened():
    print("No camera found. Please check your camera connection.")
    exit()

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

# Cooldown to prevent rapid actions
last_action_time = 0
action_cooldown = 0.5  # seconds

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Flip the frame horizontally for a later selfie-view display
    frame = cv2.flip(frame, 1)

    # Convert the BGR image to RGB
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Process the frame with MediaPipe Hands
    results = hands.process(rgb_frame)

    gesture = "unknown"
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            gesture = detect_gesture(hand_landmarks.landmark)

    # Perform action based on gesture
    current_time = time.time()
    if current_time - last_action_time > action_cooldown:
        if gesture == "open_hand":
            pyautogui.scroll(100)  # Scroll up
            last_action_time = current_time
        elif gesture == "fist":
            pyautogui.scroll(-100)  # Scroll down
            last_action_time = current_time
        elif gesture == "thumb_up":
            pyautogui.press('space')  # Like or pause/play on YouTube
            last_action_time = current_time
        elif gesture == "peace":
            pyautogui.press('space')  # Pause/Play
            last_action_time = current_time
        elif gesture == "point":
            pyautogui.click()  # Left click
            last_action_time = current_time

    # Display gesture on frame
    cv2.putText(frame, f"Gesture: {gesture}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    # Display the frame
    cv2.imshow('Gesture Detector', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
