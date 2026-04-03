# from datetime import timedelta
# import cv2
# import numpy as np
# import os

# # cap = cv2.VideoCapture("/home/bread/Coding/Tennis/practice.mp4")
# cap = cv2.VideoCapture("/home/bread/Coding/Tennis/YouTube-www youtube.mp4")

# fps = cap.get(cv2.CAP_PROP_FPS)

# fgbg = cv2.createBackgroundSubtractorMOG2()

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break  # Stop if video ends

#     # Apply background subtraction
#     fgmask = fgbg.apply(frame)

#     # Show original and foreground mask side by side
#     # cv2.imshow('Original Frame', frame)
#     cv2.imshow('Foreground Mask', fgmask)



#     # Press 'Esc' to exit
#     if cv2.waitKey(5) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()

# =============================================================

# from PIL import Image
# from util import get_limits
# from datetime import timedelta

# import os
# import cv2
# import numpy as np

# cap = cv2.VideoCapture("/home/bread/Coding/Tennis/YouTube-www youtube.mp4")

# width  = cap.get(3)  
# height = cap.get(4)

# print(width, height)

# yellow = [0, 255, 255]  # yellow in BGR colorspace

# while True:
#     ret, frame = cap.read()

#     hsvImage = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

#     lowerLimit, upperLimit = get_limits(color=yellow)

#     mask = cv2.inRange(hsvImage, lowerLimit, upperLimit)

#     mask_ = Image.fromarray(mask)

#     bbox = mask_.getbbox()

#     if bbox is not None:
#         x1, y1, x2, y2 = bbox

#         frame = cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 5)

#     cv2.imshow('frame', frame)

#     if cv2.waitKey(10) & 0xFF == 27:
#         break

# cap.release()

# cv2.destroyAllWindows()

# ==========================================================

from PIL import Image
from util import get_limits
from datetime import timedelta

import os
import cv2
import numpy as np

cap = cv2.VideoCapture("/home/bread/Coding/Tennis/YouTube-www youtube.mp4")

width  = cap.get(3)
height = cap.get(4)

print(width, height)

yellow = [0, 255, 255]  # yellow in BGR colorspace

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Convert to HSV
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Get HSV limits for yellow
    lowerLimit, upperLimit = get_limits(color=yellow)

    # Create a mask for yellow
    mask = cv2.inRange(hsv, lowerLimit, upperLimit)

    # Blur to reduce noise before circle detection
    blurred = cv2.GaussianBlur(mask, (9, 9), 2)

    # Detect circles (Hough Transform)
    circles = cv2.HoughCircles(
        blurred,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=30,
        param1=50,
        param2=15,
        minRadius=5,
        maxRadius=50
    )

    # Draw detected circles
    if circles is not None:
        circles = np.uint16(np.around(circles))
        for (x, y, r) in circles[0, :]:
            # draw circle outline
            cv2.circle(frame, (x, y), r, (0, 255, 0), 3)
            # draw center point
            cv2.circle(frame, (x, y), 2, (0, 0, 255), 3)

    cv2.imshow("frame", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()

    