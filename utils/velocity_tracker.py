# utils/velocity_tracker.py
import time

class VelocityTracker:
    def __init__(self):
        self.prev_x = 0
        self.prev_y = 0
        self.prev_time = time.time()

    def get_velocity(self, x, y):
        """
        হাতের movement speed বের করে।
        Return: (vx, vy, speed)
        """
        current_time = time.time()
        dt = current_time - self.prev_time

        if dt == 0:
            return 0, 0, 0

        vx = (x - self.prev_x) / dt
        vy = (y - self.prev_y) / dt
        speed = (vx**2 + vy**2) ** 0.5

        self.prev_x = x
        self.prev_y = y
        self.prev_time = current_time

        return vx, vy, speed

    def is_fast_swipe(self, speed, threshold=1500):
        return speed > threshold
