def fingers_up(landmarks):

    tips = [8, 12, 16, 20]
    fingers = []

    for tip in tips:
        if landmarks[tip][1] < landmarks[tip - 2][1]:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers


def is_drawing(landmarks):

    fingers = fingers_up(landmarks)

    # solo índice arriba
    return fingers == [1, 0, 0, 0]


def is_erasing(landmarks):

    fingers = fingers_up(landmarks)

    # mano cerrada
    return fingers == [0, 0, 0, 0]