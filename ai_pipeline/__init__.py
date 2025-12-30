"""
AI Pipeline Package
===================
End-to-end pipeline for IMU-driven spaceship control.

Modules:
    data_acquisition -- Streaming IMU telemetry from ESP32 + MPU6050.
    data_analysis    -- Feature engineering and preprocessing utilities.
    model            -- AI classifier training and inference pipeline.
    controller       -- Runtime bridge between AI decisions and the game.
    deployment       -- Helpers for exporting and serving trained models.

Quick Start:
    from ai_pipeline.controller import AIController
    controller = AIController()
    controller.load_model("models/latest_controller.joblib")
"""

from .controller import AIController, ControlCommand
