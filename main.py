import cv2
from core.hand_tracker import HandTracker
from modes.whiteboard_mode import WhiteboardMode


def main():

    cap = cv2.VideoCapture(0)

    ret, frame = cap.read()

    if not ret:
        print("No se pudo leer la camara")
        return

    height, width, _ = frame.shape

    tracker = HandTracker()
    whiteboard = WhiteboardMode(width, height)

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        frame = cv2.flip(frame, 1)

        hand_data = tracker.get_hand_data(frame)

        whiteboard.update(frame, hand_data)

        frame = whiteboard.draw(frame)

        cv2.imshow("Vision Board", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()