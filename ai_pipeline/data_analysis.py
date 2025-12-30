"""
Data Analysis Module
====================
Provides utilities for transforming raw IMU telemetry into features
suitable for machine learning models. Includes basic smoothing,
windowing, and feature extraction helpers.

Usage Example:
    from ai_pipeline.data_analysis import SlidingWindowFeaturizer

    featurizer = SlidingWindowFeaturizer(window_size=25, overlap=5)
    for feature_vector in featurizer.consume(sample_stream):
        print(feature_vector)
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Deque, Dict, Iterable, Iterator, List

import numpy as np

from ai_pipeline.data_acquisition import IMUSample


@dataclass
class FeatureVector:
    """Compact representation of engineered IMU features."""

    mean_ax: float
    mean_ay: float
    mean_az: float
    mean_gx: float
    mean_gy: float
    mean_gz: float
    std_ax: float
    std_ay: float
    std_az: float
    std_gx: float
    std_gy: float
    std_gz: float

    def to_list(self) -> List[float]:
        """Return features ordered for model ingestion."""
        return [
            self.mean_ax,
            self.mean_ay,
            self.mean_az,
            self.mean_gx,
            self.mean_gy,
            self.mean_gz,
            self.std_ax,
            self.std_ay,
            self.std_az,
            self.std_gx,
            self.std_gy,
            self.std_gz,
        ]

    def to_dict(self) -> Dict[str, float]:
        """Return a named mapping for debugging or logging."""
        return {
            "mean_ax": self.mean_ax,
            "mean_ay": self.mean_ay,
            "mean_az": self.mean_az,
            "mean_gx": self.mean_gx,
            "mean_gy": self.mean_gy,
            "mean_gz": self.mean_gz,
            "std_ax": self.std_ax,
            "std_ay": self.std_ay,
            "std_az": self.std_az,
            "std_gx": self.std_gx,
            "std_gy": self.std_gy,
            "std_gz": self.std_gz,
        }


class SlidingWindowFeaturizer:
    """Aggregate IMU samples into statistical feature vectors."""

    def __init__(self, window_size: int = 25, overlap: int = 5) -> None:
        if window_size <= 0:
            raise ValueError("window_size must be positive")
        if overlap >= window_size:
            raise ValueError("overlap must be smaller than window_size")
        self._window_size = window_size
        self._overlap = overlap
        self._buffer: Deque[IMUSample] = deque(maxlen=window_size)

    def _compute_features(self, samples: Iterable[IMUSample]) -> FeatureVector:
        """Compute means and standard deviations for each axis."""
        data = np.array([[s.ax, s.ay, s.az, s.gx, s.gy, s.gz] for s in samples])
        means = data.mean(axis=0)
        stds = data.std(axis=0)
        return FeatureVector(
            mean_ax=means[0],
            mean_ay=means[1],
            mean_az=means[2],
            mean_gx=means[3],
            mean_gy=means[4],
            mean_gz=means[5],
            std_ax=stds[0],
            std_ay=stds[1],
            std_az=stds[2],
            std_gx=stds[3],
            std_gy=stds[4],
            std_gz=stds[5],
        )

    def consume(self, samples: Iterator[IMUSample]) -> Iterator[FeatureVector]:
        """Yield FeatureVector objects for every completed window."""
        for sample in samples:
            self._buffer.append(sample)
            if len(self._buffer) == self._window_size:
                features = self._compute_features(self._buffer)
                yield features
                # Retain overlap samples for next window
                for _ in range(self._overlap):
                    if self._buffer:
                        self._buffer.popleft()
