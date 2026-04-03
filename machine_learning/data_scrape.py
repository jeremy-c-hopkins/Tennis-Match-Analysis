import cv2
import sys
import csv
import time
import random
from pathlib import Path


video_path = "/home/bread/Coding/Tennis/machine_learning/training_data/sinner_alcaraz.mp4"
cap = cv2.VideoCapture(video_path)

num_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

for i in range(10):

    cap.set(cv2.CAP_PROP_POS_FRAMES, random.randint(1,num_frames))
    res, frame = cap.read()

    cv2.imshow(video_path, frame)

    cv2.waitKey()

# if (cap.isOpened()== False):
#     print("Error opening video file")

# while(cap.isOpened()):
    
#     ret, frame = cap.read()
#     if ret == True:
#         cv2.imshow('Frame', frame)
        
#         if cv2.waitKey(25) & 0xFF == ord('q'):
#             break

#     else:
#         break

# cap.release()

# cv2.destroyAllWindows()