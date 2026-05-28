import cv2
import mediapipe as mp
import pyautogui

# MediaPipe setup
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7
)

# Screen size
screen_w, screen_h = pyautogui.size()

print("\n Hand mouse control started ")

# Camera
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Cannot open camera")
    exit()

while True:
    ret, frame = cap.read()
    if not ret:
        print("Can't receive frame")
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            # ---- Finger tips ----
            thumb_tip  = hand_landmarks.landmark[4]
            index_tip  = hand_landmarks.landmark[8]
            middle_tip = hand_landmarks.landmark[12]
            ring_tip   = hand_landmarks.landmark[16]
            pinky_tip  = hand_landmarks.landmark[20]

            # List of fingers (except thumb)
            fingers = [8, 12, 16, 20]

            finger_up = []

            for tip in fingers:
                if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
                    finger_up.append(1)
                else:
                    finger_up.append(0)

            # ---- Mouse move (only index finger up) ----
            if finger_up == [1, 0, 0, 0]:
                x = int(index_tip.x * screen_w)
                y = int(index_tip.y * screen_h)
                pyautogui.moveTo(x, y)

            # ---- Left click (index + middle) ----
            if finger_up == [1, 1, 0, 0]:
                pyautogui.click()

            # ---- Right click (index + middle + ring) ----
            if finger_up == [1, 1, 1, 0]:
                pyautogui.rightClick()

            # ---- Scroll (all fingers) ----
            if finger_up == [1, 1, 1, 1]:
                pyautogui.scroll(20)

    cv2.imshow("Hand Mouse Control", frame)

    if cv2.waitKey(1) & 0xFF == 27:   # ESC
        break

cap.release()
cv2.destroyAllWindows()
