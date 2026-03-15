import cv2
import mediapipe as mp


class HandTracker:

    def __init__(self):

        self.mpHands = mp.solutions.hands

        self.hands = self.mpHands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )

        self.mpDraw = mp.solutions.drawing_utils

    def get_hand_data(self, frame):

        frameRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(frameRGB)

        if not results.multi_hand_landmarks:
            return None

        hand_landmarks = results.multi_hand_landmarks[0]

        h, w, _ = frame.shape

        landmarks = []

        for lm in hand_landmarks.landmark:

            x = int(lm.x * w)
            y = int(lm.y * h)

            landmarks.append((x, y))

        self.mpDraw.draw_landmarks(
            frame,
            hand_landmarks,
            self.mpHands.HAND_CONNECTIONS
        )

        return {"landmarks": landmarks}