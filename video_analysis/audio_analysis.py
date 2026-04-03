import cv2
import numpy as np

# ---- Settings ----
VIDEO_PATH = "YouTube-www youtube.mp4"
MIN_RADIUS = 5          # minimum radius to qualify as a ball
MOTION_THRESHOLD = 20   # velocity threshold that counts as a "hit"
COOLDOWN_FRAMES = 15    # prevent double-counting hits

# HSV range for a tennis ball (yellow-green neon)
LOWER_YELLOW = np.array([20, 120, 80])
UPPER_YELLOW = np.array([35, 255, 255])

# ---- State Tracking ----
prev_center = None
prev_radius = None
velocity_history = []
hit_timestamps = []
cooldown = 0

cap = cv2.VideoCapture(VIDEO_PATH)
fps = cap.get(cv2.CAP_PROP_FPS)

frame_idx = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_idx += 1
    cooldown = max(0, cooldown - 1)

    # Convert to HSV
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Mask yellow tennis ball
    mask = cv2.inRange(hsv, LOWER_YELLOW, UPPER_YELLOW)

    # Reduce noise
    mask = cv2.erode(mask, None, iterations=2)
    mask = cv2.dilate(mask, None, iterations=2)

    # Find contours
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if contours:
        # Largest contour likely the ball
        c = max(contours, key=cv2.contourArea)
        ((x, y), radius) = cv2.minEnclosingCircle(c)

        if radius > MIN_RADIUS:
            center = (int(x), int(y))

            if prev_center is not None:
                # Compute velocity (pixel distance per frame)
                dx = center[0] - prev_center[0]
                dy = center[1] - prev_center[1]
                velocity = np.sqrt(dx*dx + dy*dy)

                velocity_history.append(velocity)

                # ---- HIT DETECTION ----
                if (
                    velocity > MOTION_THRESHOLD and
                    cooldown == 0
                ):
                    timestamp = frame_idx / fps
                    hit_timestamps.append(timestamp)
                    print(f"Hit detected at {timestamp:.2f} seconds")
                    cooldown = COOLDOWN_FRAMES   # prevent double-count hits

            prev_center = center
            prev_radius = radius

# Done
cap.release()

print("\n==== Detected Hit Timestamps ====")
for t in hit_timestamps:
    print(f"{t:.2f} seconds")
