from collections.abc import Iterable
from dataclasses import dataclass
import math
from typing import Literal

import numpy as np
from numpy.typing import NDArray
from scipy import ndimage

from motion_detection.utils import BackgroundRepresentation, Indices
from motion_estimation.types import BGRImage, GrayImage, Mask


@dataclass(frozen=True, slots=True)
class SampleBackgroundConfig:
    nb_samples: int = 20
    req_matches: int = 2
    radius: float = 20.0

    def __post_init__(self) -> None:
        if self.nb_samples < 1:
            raise ValueError("nb_samples must be positive")
        if not 1 <= self.req_matches <= self.nb_samples:
            raise ValueError("req_matches must be between 1 and nb_samples")
        if not self.radius > 0:
            raise ValueError("radius must be positive")


class SampleBackground:
    def __init__(
        self,
        config: SampleBackgroundConfig | None = None,
    ):
        self.config = config or SampleBackgroundConfig()
        self.samples: NDArray[np.uint8] | None = None

    def initialize(
        self,
        frame: GrayImage,
        rng: np.random.Generator,
    ) -> None:
        h, w = frame.shape

        self.samples = np.empty(
            (self.config.nb_samples, h, w),
            dtype=np.uint8,
        )

        for i in range(self.config.nb_samples):
            self.samples[i] = frame

    def classify(self, frame: GrayImage) -> Mask:
        samples = self._get_samples()

        diff = np.maximum(samples, frame) - np.minimum(samples, frame)

        matches = np.count_nonzero(
            diff < self.config.radius,
            axis=0,
        )

        return matches < self.config.req_matches

    def update(
        self,
        ys: Indices,
        xs: Indices,
        values: GrayImage,
        rng: np.random.Generator,
    ) -> None:
        samples = self._get_samples()

        indices = rng.integers(
            self.config.nb_samples,
            size=values.shape,
        )

        samples[indices, ys, xs] = values

    def _get_samples(self) -> NDArray[np.uint8]:
        if self.samples is None:
            raise RuntimeError("Background not initialized")

        return self.samples

    def reset(self) -> None:
        self.samples = None


@dataclass(frozen=True, slots=True)
class ExponentialBackgroundConfig:
    radius: float = 20.0
    alpha: float = 0.1

    def __post_init__(self) -> None:
        if not self.radius > 0:
            raise ValueError("radius must be positive")
        if not 0 < self.alpha <= 1:
            raise ValueError("alpha must be between 0 (exclusive) and 1")


class ExponentialBackground:
    def __init__(
        self,
        config: ExponentialBackgroundConfig | None = None,
    ):
        self.config = config or ExponentialBackgroundConfig()

        self.average: NDArray[np.int16] | None = None

    def initialize(
        self,
        frame: GrayImage,
        rng: np.random.Generator,
    ) -> None:
        self.average = frame.astype(np.int16)

    def classify(self, frame: GrayImage) -> Mask:
        average = self._get_average()

        diff = np.abs(frame - average)

        return diff >= self.config.radius

    def update(
        self,
        ys: Indices,
        xs: Indices,
        values: GrayImage,
        rng: np.random.Generator,
    ) -> None:
        average = self._get_average()

        previous = average[ys, xs]

        delta = (values - previous).astype(np.int16)

        # average[ys, xs] += (self.config.alpha * delta).astype(np.int16)

        shift = round(-math.log2(self.config.alpha))
        average[ys, xs] += (delta >> shift).astype(np.int16)

    def _get_average(self) -> NDArray[np.int16]:
        if self.average is None:
            raise RuntimeError("Background not initialized")

        return self.average

    def reset(self) -> None:
        self.average = None


@dataclass(frozen=True, slots=True)
class SimpleBackgroundConfig:
    radius: float = 20.0

    def __post_init__(self) -> None:
        if not self.radius > 0:
            raise ValueError("radius must be positive")


class SimpleBackground:
    def __init__(
        self,
        config: SimpleBackgroundConfig | None = None,
    ):
        self.config = config or SimpleBackgroundConfig()
        self.sample: GrayImage | None = None

    def initialize(self, frame: GrayImage, rng: np.random.Generator) -> None:
        self.sample = frame.copy()

    def classify(self, frame: GrayImage) -> Mask:
        sample = self._get_sample()
        diff = np.maximum(sample, frame) - np.minimum(sample, frame)
        return diff >= self.config.radius

    def update(
        self,
        ys: Indices,
        xs: Indices,
        values: GrayImage,
        rng: np.random.Generator,
    ) -> None:
        sample = self._get_sample()

        sample[ys, xs] = values

    def _get_sample(self) -> GrayImage:
        if self.sample is None:
            raise RuntimeError("Background not initialized")

        return self.sample

    def reset(self) -> None:
        self.sample = None
