# import cv2
# import sys
# import csv
# import time

# video_path = "/home/bread/Coding/Tennis/YouTube-www youtube.mp4"
# cap = cv2.VideoCapture("/home/bread/Coding/Tennis/YouTube-www youtube.mp4")

# if not cap.isOpened():
#     print("Error: Could not open video.")
#     sys.exit(1)

# fps = cap.get(cv2.CAP_PROP_FPS)
# frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

# print(f"Loaded: {video_path}")
# print(f"FPS: {fps}")
# print(f"Total frames: {frame_count}")

# # Store timestamps as (seconds)
# timestamps = []

# current_frame = 0

# def goto_frame(frame_number):
#     global current_frame
#     frame_number = max(0, min(frame_count - 1, frame_number))
#     cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
#     current_frame = frame_number

# goto_frame(0)

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     # Display frame number on image
#     text = f"Frame: {current_frame}/{frame_count}  Time: {current_frame/fps:.4f}s"
#     cv2.putText(frame, text, (30, 30),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

#     cv2.imshow("Video Timestamp Logger", frame)

#     key = cv2.waitKey(0)

#     # Quit
#     if key == ord('q'):
#         break

#     # Step forward one frame
#     elif key == 83 or key == ord('d'):  # Right arrow or 'd'
#         goto_frame(current_frame + 1)

#     # Step backward one frame
#     elif key == 81 or key == ord('a'):  # Left arrow or 'a'
#         goto_frame(current_frame - 1)

#     # Mark a timestamp (A key)
#     elif key == ord('a'):
#         t = current_frame / fps
#         timestamps.append(t)
#         print(f"[Timestamp] A: {t:.4f}s")

#     # Mark another timestamp (S key)
#     elif key == ord('s'):
#         t = current_frame / fps
#         timestamps.append(t)
#         print(f"[Timestamp] S: {t:.4f}s")

# # Save timestamps to CSV
# if timestamps:
#     output_file = f"timestamps_{int(time.time())}.csv"
#     with open(output_file, "w", newline="") as f:
#         writer = csv.writer(f)
#         writer.writerow(["timestamp_seconds"])
#         for t in timestamps:
#             writer.writerow([t])

#     print(f"\nSaved timestamps to {output_file}")
# else:
#     print("No timestamps recorded.")

# cap.release()
# cv2.destroyAllWindows()

# ========================================

# import cv2
# import sys
# import csv
# import time

# video_path = "/home/bread/Coding/Tennis/YouTube-www youtube.mp4"
# cap = cv2.VideoCapture(video_path)

# if not cap.isOpened():
#     print("Error: Could not open video.")
#     sys.exit(1)

# fps = cap.get(cv2.CAP_PROP_FPS)
# frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

# print(f"Loaded: {video_path}")
# print(f"FPS: {fps}")
# print(f"Total frames: {frame_count}")

# timestamps = []
# current_frame = 0

# def goto_frame(frame_number):
#     global current_frame
#     frame_number = max(0, min(frame_count - 1, frame_number))
#     cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
#     current_frame = frame_number

# goto_frame(0)

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     # Draw frame/time overlay
#     text = f"Frame: {current_frame}/{frame_count}  Time: {current_frame/fps:.4f}s"
#     cv2.putText(frame, text, (30, 30),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

#     cv2.imshow("Video Timestamp Logger", frame)

#     key = cv2.waitKey(0)

#     # Quit
#     if key == ord('q'):
#         break

#     # --- Frame stepping logic ---
#     # OpenCV arrow key codes:
#     # Right arrow = 83
#     # Left arrow  = 81

#     # Shift modifies the keycode by setting bit 10 (1024)
#     SHIFT_MASK = 1 << 10

#     is_shift = (key & SHIFT_MASK) != 0
#     base_key = key & 0xFF  # Strip modifier bits for comparison

#     # Shift + Right arrow → +10 frames
#     if key == (83 | SHIFT_MASK):
#         goto_frame(current_frame + 10)

#     # Shift + Left arrow → -10 frames
#     elif key == (81 | SHIFT_MASK):
#         goto_frame(current_frame - 10)

#     # Regular right arrow → +1 frame
#     elif base_key == 83:
#         goto_frame(current_frame + 1)

#     # Regular left arrow → -1 frame
#     elif base_key == 81:
#         goto_frame(current_frame - 1)

#     # Mark timestamp with A
#     elif base_key == ord('a'):
#         t = current_frame / fps
#         timestamps.append(t)
#         print(f"[Timestamp] A: {t:.4f}s")

#     # Mark timestamp with S
#     elif base_key == ord('s'):
#         t = current_frame / fps
#         timestamps.append(t)
#         print(f"[Timestamp] S: {t:.4f}s")

#     if cv2.waitKey(5) & 0xFF == 27:
#          break

# # Save timestamps
# if timestamps:
#     output_file = f"timestamps_{int(time.time())}.csv"
#     with open(output_file, "w", newline="") as f:
#         writer = csv.writer(f)
#         writer.writerow(["timestamp_seconds"])
#         for t in timestamps:
#             writer.writerow([t])

#     print(f"\nSaved timestamps to {output_file}")
# else:
#     print("No timestamps recorded.")

# cap.release()
# cv2.destroyAllWindows()

# ===============================================

#!/usr/bin/env python3
"""
video_timestamp_logger.py

- Left / Right arrow or 'a' / 'd' -> step -1 / +1 frame
- Shift+Right / Shift+Left -> attempt +10 / -10 (platform-dependent)
- '>' (Shift + .) -> +10
- '<' (Shift + ,) -> -10
- 'D' -> +10, 'A' -> -10 (capital letters)
- 'a' -> mark timestamp (also accepts 'A')
- 's' -> mark timestamp (also accepts 'S')
- Esc -> exit and save timestamps to CSV
- q -> quit without saving
"""
import cv2
import sys
import csv
import time
from pathlib import Path

# video_path = "/home/bread/Coding/Tennis/videos/sinner_sweeny.mp4"
# video_path = "/home/bread/Coding/Tennis/videos/Untitled.mov"
# video_path = "/home/bread/Coding/Tennis/videos/kobus.mp4"
video_path = "/home/bread/Coding/Tennis/videos/illona.mp4"
cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("Error: Could not open video.")
    sys.exit(1)

fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 0

print(f"Loaded: {video_path}")
print(f"FPS: {fps}")
print(f"Total frames: {frame_count}")

timestamps = []
current_frame = 0

def goto_frame(frame_number):
    """Set video to a clamped frame number and update global current_frame."""
    global current_frame
    frame_number = max(0, min(frame_count - 1, int(frame_number)))
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
    current_frame = frame_number

goto_frame(0)

window_name = "Video Timestamp Logger (Esc to save & exit, q to quit without saving)"
cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

while True:
    # Ensure we are at the requested frame before reading
    cap.set(cv2.CAP_PROP_POS_FRAMES, current_frame)
    ret, frame = cap.read()
    if not ret:
        # if we fail to read (e.g., end of file), break loop
        print("End of video or read error.")
        break

    # Overlay frame/time text
    text = f"Frame: {current_frame}/{frame_count}    Time: {current_frame / fps:.4f} s"
    cv2.putText(frame, text, (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    # Show last two timestamps delta (if available)
    if len(timestamps) >= 2:
        dt = timestamps[-1] - timestamps[-2]
        dt_text = f"Δt (last two): {dt:.4f} s"
        cv2.putText(frame, dt_text, (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

    cv2.imshow(window_name, frame)

    key = cv2.waitKey(0)  # wait indefinitely for a key press
    if key == -1:
        continue

    # Normalize key to 0-255 for character comparisons, but keep raw for arrow detection
    raw_key = key
    base_key = key & 0xFF

    # --- Quit & Save ---
    if raw_key == 27:  # Esc -> save & exit
        save_filename = f"output/timestamps_{Path(video_path).stem}.csv"
        with open(save_filename, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp_seconds"])
            for t in timestamps:
                writer.writerow([f"{t:.6f}"])
        print(f"Saved {len(timestamps)} timestamps to {save_filename}")
        break

    # Quit without saving
    if base_key == ord('q'):
        print("Quit without saving.")
        break

    # --- Frame stepping: try to cover many platforms ---
    # Arrow key codes commonly:
    # Left  = 81  , Right = 83   (works on many systems)
    # Some systems return 0 or 224 sequences; but OpenCV usually returns 81/83
    if raw_key == 83:  # Right arrow -> +1
        goto_frame(current_frame + 1)
        continue
    if raw_key == 81:  # Left arrow -> -1
        goto_frame(current_frame - 1)
        continue

    # Additional, more reliable 10x jump keys:
    # '>' (62) -> Shift + '.' : jump +10
    # '<' (60) -> Shift + ',' : jump -10
    if base_key == ord('.'):
        goto_frame(current_frame + 50)
        continue
    if base_key == ord(','):
        goto_frame(current_frame - 50)
        continue

    if base_key == ord('>'):
        goto_frame(current_frame + 150)
        continue
    if base_key == ord('<'):
        goto_frame(current_frame - 150)
        continue

    # --- Timestamp marking ---
    # Accept both lower and upper case for convenience
    if base_key == ord('a') or base_key == ord('A'):
        ts = current_frame / fps
        timestamps.append(ts)
        print(f"[Timestamp] A: frame={current_frame}, t={ts:.6f}s")
        continue
    if base_key == ord('s') or base_key == ord('S'):
        ts = current_frame / fps
        timestamps.append(ts)
        print(f"[Timestamp] S: frame={current_frame}, t={ts:.6f}s")
        continue

    # Unhandled key: print its value to help debugging
    print(f"Unhandled key: raw={raw_key}, base={base_key}")

# Cleanup
cap.release()
cv2.destroyAllWindows()
