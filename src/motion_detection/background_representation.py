import math
from dataclasses import dataclass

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
        self.sample_index = 0

    def initialize(
        self,
        frame: GrayImage,
    ) -> None:
        h, w = frame.shape

        self.samples = np.empty(
            (self.config.nb_samples, h, w),
            dtype=np.uint8,
        )

        self.samples[:] = frame
        self.sample_index = 0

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
    ) -> None:
        samples = self._get_samples()

        samples[self.sample_index, ys, xs] = values

        self.sample_index = (self.sample_index + 1) % self.config.nb_samples

    def _get_samples(self) -> NDArray[np.uint8]:
        if self.samples is None:
            raise RuntimeError("Background not initialized")

        return self.samples

    def reset(self) -> None:
        self.samples = None
        self.sample_index = 0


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
        self.shift = round(-math.log2(self.config.alpha))

        self.average: NDArray[np.int16] | None = None

    def initialize(
        self,
        frame: GrayImage,
    ) -> None:
        self.average = frame.astype(np.int16)

    def classify(self, frame: GrayImage) -> Mask:
        average = self._get_average()

        diff = np.abs(frame - average)

        return Mask(diff >= self.config.radius)

    def update(
        self,
        ys: Indices,
        xs: Indices,
        values: GrayImage,
    ) -> None:
        average = self._get_average()

        previous = average[ys, xs]

        delta = np.maximum(values, previous) - np.minimum(values, previous)
        delta >>= self.shift

        average[ys, xs] = np.where(
            values >= previous,
            previous + delta,
            previous - delta,
        ).astype(np.uint8)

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

    def initialize(self, frame: GrayImage) -> None:
        self.sample = frame.copy()

    def classify(self, frame: GrayImage) -> Mask:
        sample = self._get_sample()
        diff = np.maximum(sample, frame) - np.minimum(sample, frame)
        return Mask(diff >= self.config.radius)

    def update(
        self,
        ys: Indices,
        xs: Indices,
        values: GrayImage,
    ) -> None:
        sample = self._get_sample()

        sample[ys, xs] = values

    def _get_sample(self) -> GrayImage:
        if self.sample is None:
            raise RuntimeError("Background not initialized")

        return self.sample

    def reset(self) -> None:
        self.sample = None


def unsigned_delta(a: NDArray, b: NDArray) -> NDArray:
    return np.maximum(a, b) - np.minimum(a, b)
