"""ML model inference engine (MobileNet transfer-learning model)."""

import io
import logging
import time
from pathlib import Path
from typing import Any, Dict, Optional

import numpy as np
from PIL import Image

from config import BASE_DIR, get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# Order must match the class indices used during training. Keras
# flow_from_directory assigns indices in alphabetical folder order.
DISEASE_CLASSES = [
    "Apple___Apple_scab",
    "Apple___Black_rot",
    "Apple___Cedar_apple_rust",
    "Apple___healthy",
    "Blueberry___healthy",
    "Cherry_(including_sour)___Powdery_mildew",
    "Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight",
    "Corn_(maize)___healthy",
    "Grape___Black_rot",
    "Grape___Esca_(Black_Measles)",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
    "Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)",
    "Peach___Bacterial_spot",
    "Peach___healthy",
    "Pepper,_bell___Bacterial_spot",
    "Pepper,_bell___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Raspberry___healthy",
    "Soybean___healthy",
    "Squash___Powdery_mildew",
    "Strawberry___Leaf_scorch",
    "Strawberry___healthy",
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy",
]


def resolve_model_path() -> Path:
    """MODEL_PATH from settings; relative paths are resolved against the backend directory."""
    path = Path(settings.MODEL_PATH)
    return path if path.is_absolute() else BASE_DIR / path


class InferenceEngine:
    """Loads the trained model once and runs predictions."""

    def __init__(self, model_path: Path):
        if not model_path.is_file():
            raise FileNotFoundError(
                f"Model file not found at {model_path}. "
                "Place plant_disease_model.keras there or set MODEL_PATH."
            )

        import tensorflow as tf

        # compile=False: inference only, so skip restoring loss/optimizer state.
        self.model = tf.keras.models.load_model(model_path, compile=False)
        self.image_size = settings.IMAGE_SIZE

        num_outputs = self.model.output_shape[-1]
        if num_outputs != len(DISEASE_CLASSES):
            raise ValueError(
                f"Model has {num_outputs} outputs but {len(DISEASE_CLASSES)} class labels are defined"
            )
        logger.info(f"Loaded model '{self.model.name}' from {model_path}")

    def _preprocess(self, image_bytes: bytes) -> np.ndarray:
        """Decode, resize to the model input size and scale to 0-1 (same as training)."""
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        img = img.resize((self.image_size, self.image_size))
        arr = np.asarray(img, dtype=np.float32) / 255.0
        return np.expand_dims(arr, axis=0)

    def predict_from_bytes(self, image_bytes: bytes) -> Dict[str, Any]:
        """Predict the disease class for one image."""
        start_time = time.time()

        probs = self.model.predict(self._preprocess(image_bytes), verbose=0)[0]

        top_5_indices = np.argsort(probs)[-5:][::-1]
        top_5 = [
            {"disease": DISEASE_CLASSES[int(idx)], "confidence": float(probs[int(idx)])}
            for idx in top_5_indices
        ]
        predicted_idx = int(np.argmax(probs))

        return {
            "predicted_disease": DISEASE_CLASSES[predicted_idx],
            "confidence_score": float(probs[predicted_idx]),
            "top_5_predictions": top_5,
            "inference_time_ms": (time.time() - start_time) * 1000,
        }


_engine: Optional[InferenceEngine] = None


def load_engine() -> InferenceEngine:
    """Load the model (called once at application startup)."""
    global _engine
    if _engine is None:
        _engine = InferenceEngine(resolve_model_path())
    return _engine


def get_engine() -> InferenceEngine:
    """Return the loaded engine, loading it on first use if startup did not."""
    return _engine or load_engine()


def is_model_loaded() -> bool:
    return _engine is not None
