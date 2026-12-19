import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple, Union

import numpy as np
from PIL import Image
from django.conf import settings

_model = None
_model_lock = threading.Lock()


def _load_model():
    global _model
    if _model is not None:
        return _model
    with _model_lock:
        if _model is not None:
            return _model
        model_path = Path(settings.MODEL_PATH)
        if not model_path.exists():
            raise FileNotFoundError(f"Model file not found at {model_path}")

        # Try multiple loaders for best compatibility across TF/Keras versions
        errors = []
        # 1) TensorFlow's loader (typical for SavedModel and many H5 files)
        try:
            from tensorflow.keras.models import load_model as tf_load_model
            _model = tf_load_model(model_path, compile=False)
            return _model
        except Exception as e1:
            errors.append(f"tf.keras load_model: {e1}")

        # 2) Keras v3 legacy loader for older Keras 2 / tf.keras H5 files
        try:
            from keras.saving import legacy as keras_legacy
            _model = keras_legacy.load_model(model_path, compile=False)
            return _model
        except Exception as e2:
            errors.append(f"keras.saving.legacy.load_model: {e2}")

        # 3) Keras modern loader with safe_mode disabled
        try:
            from keras.models import load_model as k_load_model
            _model = k_load_model(model_path, compile=False, safe_mode=False)
            return _model
        except Exception as e3:
            errors.append(f"keras load_model(safe_mode=False): {e3}")

        raise RuntimeError(
            "Failed to load model. Common cause: H5 saved with older Keras/tf.keras "
            "and running with newer Keras 3. Try converting the model on a matching "
            "environment to SavedModel or .keras format and point MODEL_PATH to it.\n"
            + " | ".join(errors)
        )


def _prepare_image(img: Image.Image, target_size: Tuple[int, int]) -> np.ndarray:
    # Convert to RGB to be safe
    img = img.convert('RGB').resize(target_size)
    arr = np.array(img).astype('float32') / 255.0
    # Add batch dimension
    return np.expand_dims(arr, axis=0)


@dataclass
class PredictionResult:
    label: str
    probability: float
    probs: dict | None = None  # mapping label -> probability


def predict_image(image_source: Union[Path, Image.Image]) -> PredictionResult:
    model = _load_model()
    # Infer input shape (batch, h, w, c)
    input_shape = getattr(model, 'input_shape', None)
    if input_shape is None or len(input_shape) != 4:
        # fallback common size
        target_size = (224, 224)
    else:
        target_size = (int(input_shape[1]), int(input_shape[2]))

    if isinstance(image_source, Image.Image):
        x = _prepare_image(image_source, target_size)
    else:
        with Image.open(image_source) as img:
            x = _prepare_image(img, target_size)
    preds = model.predict(x)
    preds = np.array(preds)

    class_labels = getattr(settings, 'CLASS_LABELS', []) or []

    # If predictions are shape (1, N) or (N,) treat as N-class probabilities
    if preds.ndim == 2 and preds.shape[0] == 1 and preds.shape[1] >= 2:
        vec = preds[0]
        idx = int(np.argmax(vec))
        if class_labels and len(class_labels) == len(vec):
            label = class_labels[idx]
            probs = {class_labels[i]: float(vec[i]) for i in range(len(vec))}
        else:
            # Generic labels if not provided
            label = f"Class {idx}"
            probs = {f"Class {i}": float(vec[i]) for i in range(len(vec))}
        prob = float(vec[idx])
        return PredictionResult(label=label, probability=prob, probs=probs)

    if preds.ndim == 1 and preds.shape[0] >= 2:
        vec = preds
        idx = int(np.argmax(vec))
        if class_labels and len(class_labels) == len(vec):
            label = class_labels[idx]
            probs = {class_labels[i]: float(vec[i]) for i in range(len(vec))}
        else:
            label = f"Class {idx}"
            probs = {f"Class {i}": float(vec[i]) for i in range(len(vec))}
        prob = float(vec[idx])
        return PredictionResult(label=label, probability=prob, probs=probs)

    # Binary cases
    if preds.ndim == 2 and preds.shape[1] == 1:
        prob = float(preds[0][0])
        label = 'Pneumonia' if prob >= 0.5 else 'Normal'
        return PredictionResult(label=label, probability=prob, probs={'Pneumonia': prob, 'Normal': 1.0 - prob})

    if preds.ndim == 2 and preds.shape[1] == 2:
        # assume softmax [Normal, Pneumonia]
        prob = float(preds[0][1])
        return PredictionResult(label=('Pneumonia' if prob >= 0.5 else 'Normal'), probability=prob,
                                probs={'Normal': float(preds[0][0]), 'Pneumonia': float(preds[0][1])})

    # Fallback: take max of everything
    prob = float(np.max(preds))
    return PredictionResult(label=('Pneumonia' if prob >= 0.5 else 'Normal'), probability=prob)
