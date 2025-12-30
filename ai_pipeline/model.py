"""
Model Module
============
Implements training and inference utilities for mapping IMU-derived
feature vectors to high-level control intents (e.g., move left, move
right, shoot).

Workflow Overview:
------------------
1. Collect labelled IMU recordings while piloting the spaceship.
2. Convert raw samples into statistical features.
3. Train a classifier using the collected dataset.
4. Export the fitted model for runtime inference.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Tuple

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split

from ai_pipeline.data_analysis import FeatureVector

_LOGGER = logging.getLogger(__name__)

# Labels expected by the classifier
# Feel free to adjust based on recording protocol.
SUPPORTED_ACTIONS = ["idle", "left", "right", "up", "down", "shoot"]


@dataclass
class TrainingSample:
    """Container bundling features and the associated label."""

    features: FeatureVector
    label: str

    def to_array(self) -> np.ndarray:
        return np.array(self.features.to_list(), dtype=np.float32)


class IMUClassifier:
    """Random forest wrapper for classifying IMU feature windows."""

    def __init__(self) -> None:
        self._model = RandomForestClassifier(n_estimators=200, random_state=42)
        self._fitted = False

    def fit(self, samples: Iterable[TrainingSample], test_size: float = 0.2) -> str:
        """Train the classifier and return a text report."""
        feature_matrix: List[np.ndarray] = []
        labels: List[str] = []
        for sample in samples:
            if sample.label not in SUPPORTED_ACTIONS:
                _LOGGER.debug("Skipping unsupported label: %s", sample.label)
                continue
            feature_matrix.append(sample.to_array())
            labels.append(sample.label)
        if not feature_matrix:
            raise ValueError("No valid samples provided for training")
        X = np.vstack(feature_matrix)
        y = np.array(labels)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, stratify=y, random_state=42)
        self._model.fit(X_train, y_train)
        self._fitted = True
        predictions = self._model.predict(X_test)
        report = classification_report(y_test, predictions, labels=SUPPORTED_ACTIONS, zero_division=0)
        _LOGGER.info("Training complete")
        _LOGGER.debug("\n%s", report)
        return report

    def predict(self, feature_vector: FeatureVector) -> str:
        """Predict the control action for a single feature vector."""
        if not self._fitted:
            raise RuntimeError("Model is not trained. Call fit() or load() first.")
        probabilities = self._model.predict_proba([feature_vector.to_list()])[0]
        best_index = int(np.argmax(probabilities))
        return self._model.classes_[best_index]

    def predict_with_confidence(self, feature_vector: FeatureVector) -> Tuple[str, float]:
        """Return the predicted action along with its probability."""
        if not self._fitted:
            raise RuntimeError("Model is not trained. Call fit() or load() first.")
        probabilities = self._model.predict_proba([feature_vector.to_list()])[0]
        best_index = int(np.argmax(probabilities))
        return self._model.classes_[best_index], float(probabilities[best_index])

    def save(self, path: Path) -> None:
        """Persist the trained model to disk."""
        if not self._fitted:
            raise RuntimeError("Model is not trained. Cannot save unfitted model.")
        path = path.resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self._model, path)
        _LOGGER.info("Saved IMU classifier to %s", path)

    def load(self, path: Path) -> None:
        """Load a trained model from disk."""
        path = path.resolve()
        if not path.exists():
            raise FileNotFoundError(path)
        self._model = joblib.load(path)
        self._fitted = True
        _LOGGER.info("Loaded IMU classifier from %s", path)
