"""Backend tests that run without PostgreSQL or Redis.

Run from the backend/ directory:  pytest
"""

import io
from pathlib import Path

import pytest
from PIL import Image

from config import INSECURE_SECRET_KEY, Settings
from app.ml.inference import DISEASE_CLASSES, InferenceEngine, resolve_model_path
from app.ml.preprocessing import ImageValidator


def _png_bytes(size=(300, 300), color=(60, 140, 50)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return buf.getvalue()


# --- configuration -----------------------------------------------------------

def test_placeholder_secret_rejected_when_not_debug():
    with pytest.raises(ValueError, match="SECRET_KEY"):
        Settings(_env_file=None, DEBUG=False, SECRET_KEY=INSECURE_SECRET_KEY)


def test_placeholder_secret_allowed_in_debug():
    assert Settings(_env_file=None, DEBUG=True, SECRET_KEY=INSECURE_SECRET_KEY).DEBUG


def test_real_secret_accepted():
    assert Settings(_env_file=None, DEBUG=False, SECRET_KEY="x" * 48).SECRET_KEY == "x" * 48


# --- routes ------------------------------------------------------------------

def test_fixed_prediction_routes_declared_before_id_route():
    """'/health' and '/stats/overview' must not be captured by '/{prediction_id}'."""
    from app.api.routes.predictions import router

    paths = [route.path for route in router.routes]
    id_route = paths.index("/api/v1/predictions/{prediction_id}")
    assert paths.index("/api/v1/predictions/health") < id_route
    assert paths.index("/api/v1/predictions/stats/overview") < id_route


# --- image validation --------------------------------------------------------

def test_validator_accepts_normal_image():
    assert ImageValidator.validate_file(_png_bytes(), "leaf.png") == (True, "Valid")


@pytest.mark.parametrize(
    "data, name, expected",
    [
        (_png_bytes(), "leaf.bmp", "not allowed"),
        (_png_bytes(size=(16, 16)), "tiny.png", "at least"),
        (b"not an image", "fake.png", "Invalid image"),
    ],
)
def test_validator_rejects_bad_input(data, name, expected):
    valid, message = ImageValidator.validate_file(data, name)
    assert not valid and expected in message


def test_validator_enforces_max_size():
    valid, message = ImageValidator.validate_file(_png_bytes(), "leaf.png", max_size=10)
    assert not valid and "exceeds" in message


# --- model -------------------------------------------------------------------

def test_class_labels_are_in_training_order():
    """Keras flow_from_directory indexes classes alphabetically."""
    assert len(DISEASE_CLASSES) == 38
    assert DISEASE_CLASSES == sorted(DISEASE_CLASSES)


def test_missing_model_file_fails_fast(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        InferenceEngine(tmp_path / "missing.keras")


@pytest.mark.skipif(not resolve_model_path().is_file(), reason="model file not present")
def test_real_model_prediction_shape():
    engine = InferenceEngine(resolve_model_path())
    result = engine.predict_from_bytes(_png_bytes())

    assert result["predicted_disease"] in DISEASE_CLASSES
    assert 0.0 <= result["confidence_score"] <= 1.0
    assert len(result["top_5_predictions"]) == 5
    confidences = [p["confidence"] for p in result["top_5_predictions"]]
    assert confidences == sorted(confidences, reverse=True)
