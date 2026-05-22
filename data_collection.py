# import cv2
# from cvzone.HandTrackingModule import HandDetector
# import numpy as np
# import os

# # -------- SETTINGS --------
# DATASET_PATH = "C:/Users/Anjali/Downloads/archive/ASL_Dataset/Train"
#    # change A → B, C... later
# IMG_SIZE = 224
# OFFSET = 20

# os.makedirs(DATASET_PATH, exist_ok=True)

# cap = cv2.VideoCapture(0)
# detector = HandDetector(maxHands=1)

# count = len(os.listdir(DATASET_PATH))
# save = False

# while True:
#     success, img = cap.read()
#     img = cv2.flip(img, 1)

#     hands, img = detector.findHands(img)

#     if hands:
#         hand = hands[0]
#         x, y, w, h = hand['bbox']

#         h_img, w_img, _ = img.shape

#         x1 = max(0, x - OFFSET)
#         y1 = max(0, y - OFFSET)
#         x2 = min(w_img, x + w + OFFSET)
#         y2 = min(h_img, y + h + OFFSET)

#         crop = img[y1:y2, x1:x2]

#         # -------- PREPROCESS ----------
#         gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
#         blur = cv2.GaussianBlur(gray, (5, 5), 2)

#         th = cv2.adaptiveThreshold(
#             blur, 255,
#             cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
#             cv2.THRESH_BINARY_INV,
#             11, 2
#         )

#         # -------- CENTER ----------
#         final = np.ones((IMG_SIZE, IMG_SIZE), np.uint8) * 255

#         h_c, w_c = th.shape

#         scale = IMG_SIZE / max(h_c, w_c)
#         new_h = int(h_c * scale)
#         new_w = int(w_c * scale)

#         resized = cv2.resize(th, (new_w, new_h))

#         final[
#             (IMG_SIZE - new_h)//2:(IMG_SIZE - new_h)//2 + new_h,
#             (IMG_SIZE - new_w)//2:(IMG_SIZE - new_w)//2 + new_w
#         ] = resized

#         cv2.imshow("Processed", final)

#         if save:
#             cv2.imwrite(f"{DATASET_PATH}/{count}.jpg", final)
#             count += 1

#     cv2.imshow("Webcam", img)

#     key = cv2.waitKey(1)

#     if key == ord('s'):
#         save = not save   # toggle saving

#     if key == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()

import cv2
from cvzone.HandTrackingModule import HandDetector
import numpy as np
import os
import string

# -------- SETTINGS --------
BASE_PATH = "dataset"   # your dataset folder
IMG_SIZE = 224
OFFSET = 20

# Create dataset folders A-Z
os.makedirs(BASE_PATH, exist_ok=True)
for ch in string.ascii_uppercase:
    os.makedirs(os.path.join(BASE_PATH, ch), exist_ok=True)

current_class = 'A'

cap = cv2.VideoCapture(0)
detector = HandDetector(maxHands=1)

count = len(os.listdir(os.path.join(BASE_PATH, current_class)))
save = False

print("👉 Press 's' to Start/Stop saving")
print("👉 Press 'n' for Next class")
print("👉 Press 'ESC' to Exit")

while True:
    success, img = cap.read()
    if not success:
        continue

    img = cv2.flip(img, 1)
    hands, img = detector.findHands(img)

    if hands:
        hand = hands[0]
        x, y, w, h = hand['bbox']

        h_img, w_img, _ = img.shape

        # Safe bounding box
        x1 = max(0, x - OFFSET)
        y1 = max(0, y - OFFSET)
        x2 = min(w_img, x + w + OFFSET)
        y2 = min(h_img, y + h + OFFSET)

        crop = img[y1:y2, x1:x2]

        # -------- PREPROCESS ----------
        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 2)

        th = cv2.adaptiveThreshold(
            blur, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV,
            11, 2
        )

        # -------- RESIZE + CENTER ----------
        final = np.ones((IMG_SIZE, IMG_SIZE), np.uint8) * 255

        h_c, w_c = th.shape
        scale = IMG_SIZE / max(h_c, w_c)

        new_h = int(h_c * scale)
        new_w = int(w_c * scale)

        resized = cv2.resize(th, (new_w, new_h))

        final[
            (IMG_SIZE - new_h)//2:(IMG_SIZE - new_h)//2 + new_h,
            (IMG_SIZE - new_w)//2:(IMG_SIZE - new_w)//2 + new_w
        ] = resized

        cv2.imshow("Processed", final)

        # -------- AUGMENTATION ----------
        if save:
            save_path = os.path.join(BASE_PATH, current_class)

            # 1. Original
            filename = f"{current_class}_{count}.jpg"
            cv2.imwrite(os.path.join(save_path, filename), final)

            # 2. Brightness variation
            alpha = np.random.uniform(0.8, 1.2)
            beta = np.random.randint(-20, 20)
            bright = cv2.convertScaleAbs(final, alpha=alpha, beta=beta)

            cv2.imwrite(os.path.join(save_path, f"{current_class}_{count}_b.jpg"), bright)

            # 3. Flipped
            flipped = cv2.flip(final, 1)
            cv2.imwrite(os.path.join(save_path, f"{current_class}_{count}_f.jpg"), flipped)

            count += 1

    # -------- DISPLAY ----------
    cv2.putText(img, f"Class: {current_class}", (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

    cv2.putText(img, f"Count: {count}", (10, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255,0,0), 2)

    cv2.imshow("Webcam", img)

    key = cv2.waitKey(1)

    # Start/Stop saving
    if key == ord('s'):
        save = not save
        print("Saving:", save)

    # Next class
    elif key == ord('n'):
        current_class = chr(ord(current_class) + 1)

        if current_class > 'Z':
            current_class = 'A'

        count = len(os.listdir(os.path.join(BASE_PATH, current_class)))
        print("➡ Switched to:", current_class)

    # Exit
    elif key == 27:
        break

cap.release()
cv2.destroyAllWindows()