# import numpy as np
# import cv2
# import os
# from tensorflow.keras.utils import to_categorical
# from tensorflow.keras.models import Sequential
# from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense

# DATA_PATH = "C:/Users/Anjali/Downloads/archive/ASL_Dataset/Train"
# IMG_SIZE = 224

# labels = sorted(os.listdir(DATA_PATH))
# label_map = {label:i for i, label in enumerate(labels)}

# X = []
# y = []

# for label in labels:
#     path = os.path.join(DATA_PATH, label)

#     for img_name in os.listdir(path):
#         img_path = os.path.join(path, img_name)

#         img = cv2.imread(img_path, 0)

#         # 🔴 IMPORTANT CHECK
#         if img is None:
#             print(f"Skipping bad image: {img_path}")
#             continue

#         img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))

#         X.append(img)
#         y.append(label_map[label])
# X = np.array(X).reshape(-1, IMG_SIZE, IMG_SIZE, 1) / 255.0
# y = to_categorical(y)

# # -------- MODEL --------
# model = Sequential([
#     Conv2D(32, (3,3), activation='relu', input_shape=(IMG_SIZE, IMG_SIZE,1)),
#     MaxPooling2D(),

#     Conv2D(64, (3,3), activation='relu'),
#     MaxPooling2D(),

#     Flatten(),
#     Dense(128, activation='relu'),
#     Dense(len(labels), activation='softmax')
# ])

# model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

# model.fit(X, y, epochs=10)

# model.save("sign_model.h5")

# print("✅ Model Trained & Saved")
import os
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout, BatchNormalization

# -------- SETTINGS --------
DATA_PATH = "dataset"
IMG_SIZE = 128   # 🔥 reduced size (important)
BATCH_SIZE = 32

# -------- DATA GENERATOR --------
train_datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2,
    rotation_range=10,
    zoom_range=0.1,
    width_shift_range=0.1,
    height_shift_range=0.1
)

train_generator = train_datagen.flow_from_directory(
    DATA_PATH,
    target_size=(IMG_SIZE, IMG_SIZE),
    color_mode='grayscale',
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='training'
)

val_generator = train_datagen.flow_from_directory(
    DATA_PATH,
    target_size=(IMG_SIZE, IMG_SIZE),
    color_mode='grayscale',
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='validation'
)

# -------- MODEL --------
model = Sequential([

    Conv2D(32, (3,3), activation='relu', input_shape=(IMG_SIZE, IMG_SIZE,1)),
    BatchNormalization(),
    MaxPooling2D(),

    Conv2D(64, (3,3), activation='relu'),
    BatchNormalization(),
    MaxPooling2D(),

    Conv2D(128, (3,3), activation='relu'),
    BatchNormalization(),
    MaxPooling2D(),

    Flatten(),

    Dense(256, activation='relu'),
    Dropout(0.5),

    Dense(train_generator.num_classes, activation='softmax')
])

model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

model.summary()

# -------- TRAIN --------
model.fit(
    train_generator,
    validation_data=val_generator,
    epochs=10
)

# -------- SAVE --------
model.save("sign_model.h5")

print("🎉 Training completed without memory issue!")