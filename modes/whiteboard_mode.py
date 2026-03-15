import cv2
import numpy as np
import math
from utils.smothing import SmoothPoint


class WhiteboardMode:

    def __init__(self, width, height):

        self.width = width
        self.height = height

        self.smoother = SmoothPoint(alpha=0.18)

        self.canvas = np.zeros((height, width, 3), dtype=np.uint8)

        self.last_point = None
        self.cursor = None

        # historial de puntos para curvas
        self.stroke_points = []

    # -----------------------------

    def distance(self, p1, p2):

        return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

    # -----------------------------
    # PINCH
    # -----------------------------

    def is_pinch(self, landmarks):

        thumb = landmarks[4]
        index = landmarks[8]

        dist = self.distance(thumb, index)

        return dist < 35

    # -----------------------------
    # 3 DEDOS BORRAR
    # -----------------------------

    def is_three_fingers(self, landmarks):

        index_up = landmarks[8][1] < landmarks[6][1]
        middle_up = landmarks[12][1] < landmarks[10][1]
        ring_up = landmarks[16][1] < landmarks[14][1]

        pinky_down = landmarks[20][1] > landmarks[18][1]

        return index_up and middle_up and ring_up and pinky_down

    # -----------------------------
    # INTERPOLACIÓN
    # -----------------------------

    def interpolate(self, p1, p2):

        dist = self.distance(p1, p2)

        steps = int(dist / 2)

        points = []

        if steps < 1:
            return []

        for i in range(steps):

            t = i / steps

            x = int(p1[0] + (p2[0] - p1[0]) * t)
            y = int(p1[1] + (p2[1] - p1[1]) * t)

            points.append((x, y))

        return points

    # -----------------------------
    # BEZIER SMOOTHING
    # -----------------------------

    def draw_bezier(self):

        if len(self.stroke_points) < 3:
            return

        p0 = self.stroke_points[-3]
        p1 = self.stroke_points[-2]
        p2 = self.stroke_points[-1]

        for t in np.linspace(0, 1, 10):

            x = int(
                (1 - t) ** 2 * p0[0]
                + 2 * (1 - t) * t * p1[0]
                + t ** 2 * p2[0]
            )

            y = int(
                (1 - t) ** 2 * p0[1]
                + 2 * (1 - t) * t * p1[1]
                + t ** 2 * p2[1]
            )

            cv2.circle(
                self.canvas,
                (x, y),
                2,
                (0, 0, 255),
                -1
            )

    # -----------------------------

    def update(self, frame, hand_data):

        if hand_data is None:

            self.last_point = None
            self.cursor = None
            self.stroke_points = []

            return

        landmarks = hand_data["landmarks"]

        # usar promedio para estabilidad
        x = int((landmarks[8][0] + landmarks[6][0]) / 2)
        y = int((landmarks[8][1] + landmarks[6][1]) / 2)

        x, y = self.smoother.update(x, y)

        self.cursor = (x, y)

        pinch = self.is_pinch(landmarks)
        erase = self.is_three_fingers(landmarks)

        # -----------------------------
        # DIBUJAR
        # -----------------------------

        if pinch:

            if self.last_point is None:

                self.last_point = self.cursor
                self.stroke_points = [self.cursor]

                return

            dist = self.distance(self.last_point, self.cursor)

            if dist > 3:

                points = self.interpolate(self.last_point, self.cursor)

                for p in points:
                    self.stroke_points.append(p)

                self.stroke_points.append(self.cursor)

                self.draw_bezier()

                self.last_point = self.cursor

        # -----------------------------
        # BORRAR
        # -----------------------------

        elif erase:

            cv2.circle(
                self.canvas,
                self.cursor,
                50,
                (0, 0, 0),
                -1
            )

            self.last_point = None
            self.stroke_points = []

        else:

            self.last_point = None
            self.stroke_points = []

    # -----------------------------

    def draw(self, frame):

        combined = cv2.add(frame, self.canvas)

        cv2.putText(
            combined,
            "Modo: Pizarra Libre",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255, 255, 255),
            2
        )

        if self.cursor is not None:

            color = (255, 0, 0)

            if self.last_point is not None:
                color = (0, 255, 0)

            cv2.circle(
                combined,
                self.cursor,
                10,
                color,
                -1
            )

        return combined