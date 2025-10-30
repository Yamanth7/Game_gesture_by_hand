import cv2
import mediapipe as mp
import keyboard as kb

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# Start webcam
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Cannot open camera")
    exit()



def land(landmarks):
    return [
        landmarks[4].x < landmarks[2].x,
        landmarks[8].y < landmarks[6].y,
        landmarks[12].y < landmarks[10].y,
        landmarks[16].y < landmarks[14].y,
        landmarks[20].y < landmarks[19].y,
    ]
Lgesture = "None"
while True:
    ret, frame = cap.read()
    
    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Process the frame
    result = hands.process(rgb_frame)


    gesture = "None"  # Default value

    # Draw hand landmarks
    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            landmarks = hand_landmarks.landmark
            finger= land(landmarks)
            if finger == [True, True, True, True, True]:
                gesture = "openhand"
            elif finger == [False, False, False, False, False]:
                gesture = "REST"
            elif finger == [False,True,False,False,False]:
                gesture = "swipe left"
            elif finger == [False,False,False,False,True]:
                gesture = "swipe right"
            elif finger == [True,False,False,False,False]:
                gesture = "DOWN"
            
            '''keyboard control'''
            if gesture != Lgesture:
                for k in ['w','a','s','d']:
                    kb.release(k)
                if gesture == "openhand":
                    kb.press('w')
                elif gesture == "DOWN":
                    kb.press('s')
                elif gesture == "swipe right":
                    kb.press('d')
                elif gesture == "swipe left":
                    kb.press('a')
                Lgesture = gesture

            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Print landmark coordinates
            for id, lm in enumerate(hand_landmarks.landmark):
                h, w, _ = frame.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                cv2.putText(frame, str(id), (cx, cy), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 0), 1)

    # Always show and print gesture
    cv2.putText(frame, f"gesture: {gesture}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    print(gesture)
    cv2.imshow("Hand Detection", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()