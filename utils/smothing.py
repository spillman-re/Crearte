class SmoothPoint:

    def __init__(self, alpha=0.3):

        self.alpha = alpha
        self.last_x = None
        self.last_y = None

    def update(self, x, y):

        if self.last_x is None:

            self.last_x = x
            self.last_y = y
            return x, y

        smooth_x = int(self.last_x * (1 - self.alpha) + x * self.alpha)
        smooth_y = int(self.last_y * (1 - self.alpha) + y * self.alpha)

        self.last_x = smooth_x
        self.last_y = smooth_y

        return smooth_x, smooth_y