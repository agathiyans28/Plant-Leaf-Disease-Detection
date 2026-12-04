"""
Training script used to produce plant_disease_model.keras (MobileNet transfer learning).

Originally run as a Google Colab notebook. The shell commands below were notebook
cells (prefixed with `!`). Run them in a terminal / Colab cell before this script:

    kaggle datasets download -d vipoooool/new-plant-diseases-dataset
    mkdir plant_diseases_dataset
    unzip /content/new-plant-diseases-dataset.zip -d /content/plant_diseases_dataset

Requires a Kaggle API token (~/.kaggle/kaggle.json). The final save step mounts
Google Drive and only works inside Colab; change the save path to run elsewhere.

Note: the backend expects the saved file at
backend/app/ml/models/plant_disease_model.keras
"""

# Import packages
import tensorflow as tf
from tensorflow import keras
import matplotlib.pyplot as plt
import numpy as np
import os
from keras.applications import mobilenet

base_dir = "/content/plant_diseases_dataset/New Plant Diseases Dataset(Augmented)/New Plant Diseases Dataset(Augmented)"
image_size = 256
batch_size = 32


# Image Generator For Train Data
train_datagen = keras.preprocessing.image.ImageDataGenerator(rescale = 1/255.0,
                                                            shear_range = 0.2,
                                                            zoom_range = 0.2,
                                                            width_shift_range = 0.2,
                                                            height_shift_range = 0.2,
                                                            fill_mode="nearest")

train_data = train_datagen.flow_from_directory(os.path.join(base_dir,"train"),
                                               target_size=(image_size,image_size),
                                               batch_size=batch_size,
                                               class_mode="categorical"
                                              )

test_datagen = keras.preprocessing.image.ImageDataGenerator(rescale = 1/255.0)
test_data = test_datagen.flow_from_directory(os.path.join(base_dir,"valid"),
                                               target_size=(image_size,image_size),
                                               batch_size=batch_size,
                                               class_mode="categorical"
                                              )

categories = list(train_data.class_indices.keys())
print(categories)

train_data.image_shape

base_model = keras.applications.MobileNet(weights="imagenet",include_top=False,input_shape=(image_size,image_size,3))

base_model.trainable = False
inputs = keras.Input(shape=(image_size,image_size,3))
x = base_model(inputs,training=False)
x = keras.layers.GlobalAveragePooling2D()(x)
x = keras.layers.Dropout(0.2)(x)
x = keras.layers.Dense(len(categories),activation="softmax")(x)
model = keras.Model(inputs=inputs, outputs=x, name="Plant_Disease_MobileNet")

model.summary()


optimizer = keras.optimizers.Adam()
model.compile(optimizer=optimizer,loss=keras.losses.CategoricalCrossentropy(from_logits=True),metrics=[keras.metrics.CategoricalAccuracy()])

history = model.fit(train_data,
          validation_data=test_data,
          epochs=25,
          steps_per_epoch=150,
          validation_steps=100
         )

print("[INFO] Calculating model accuracy")
scores = model.evaluate(test_data)
print(f"Test Accuracy: {scores[1]*100}")

# save the model to disk
from google.colab import drive
drive.mount("/content/drive", force_remount=True)
print("[INFO] Saving model...")
model.save('/content/drive/MyDrive/Plant_Diseases_Detection/modal/MobileNet_model.keras')

print("[INFO] Saved..")
