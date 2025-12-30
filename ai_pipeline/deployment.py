"""
Deployment Module
=================
Utilities for packaging the trained classifier and exposing it to the
game runtime. Supports both local file deployment and a lightweight
FastAPI server for remote inference.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

try:
    from fastapi import FastAPI
    from pydantic import BaseModel
    import uvicorn
except ImportError:  # pragma: no cover
    FastAPI = None  # type: ignore
    BaseModel = object  # type: ignore
    uvicorn = None

from ai_pipeline.data_analysis import FeatureVector
from ai_pipeline.model import IMUClassifier

_LOGGER = logging.getLogger(__name__)


class FeatureRequest(BaseModel):  # type: ignore
    """Request body schema for inference API."""

    features: list[float]


class DeploymentHelper:
    """Handle loading and serving the IMU classifier."""

    def __init__(self, model_path: Path) -> None:
        self._model_path = model_path
        self._classifier = IMUClassifier()

    def load(self) -> None:
        """Load the classifier from disk."""
        self._classifier.load(self._model_path)

    def to_controller(self) -> IMUClassifier:
        """Return the loaded classifier instance."""
        if not hasattr(self._classifier, "_fitted") or not self._classifier._fitted:  # type: ignore[attr-defined]
            raise RuntimeError("Classifier not loaded. Call load() first.")
        return self._classifier

    def create_api(self) -> "FastAPI":
        """Create a FastAPI app exposing a /predict endpoint."""
        if FastAPI is None:
            raise RuntimeError("fastapi is not installed. Install with 'pip install fastapi uvicorn'.")
        app = FastAPI(title="IMU Controller API")
        classifier = self._classifier

        @app.post("/predict")
        # type: ignore[misc]
        def predict(request: FeatureRequest) -> dict[str, float | str]:
            vector = FeatureVector(
                mean_ax=request.features[0],
                mean_ay=request.features[1],
                mean_az=request.features[2],
                mean_gx=request.features[3],
                mean_gy=request.features[4],
                mean_gz=request.features[5],
                std_ax=request.features[6],
                std_ay=request.features[7],
                std_az=request.features[8],
                std_gx=request.features[9],
                std_gy=request.features[10],
                std_gz=request.features[11],
            )
            action, confidence = classifier.predict_with_confidence(vector)
            return {"action": action, "confidence": confidence}

        return app

    def serve(self, host: str = "0.0.0.0", port: int = 8000) -> None:
        """Start the FastAPI server."""
        if uvicorn is None:
            raise RuntimeError("uvicorn is not installed. Install with 'pip install uvicorn'.")
        app = self.create_api()
        uvicorn.run(app, host=host, port=port)


def export_model(classifier: IMUClassifier, output_dir: Path, name: str = "imu_controller.joblib") -> Path:
    """Persist the fitted model to the given directory."""
    output_dir.mkdir(parents=True, exist_ok=True)
    model_path = output_dir / name
    classifier.save(model_path)
    _LOGGER.info("Exported model to %s", model_path)
    return model_path
