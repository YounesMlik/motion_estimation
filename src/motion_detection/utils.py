from collections.abc import Callable, Iterable, Iterator
from typing import Protocol

import numpy as np
from numpy.typing import NDArray
from scipy.ndimage import median_filter

from motion_estimation.types import (
    BGR2gray,
    BGRImage,
    GrayImage,
    Mask,
    gray2BGR,
    mask2gray,
)

Indices = NDArray[np.intp]


class BackgroundModel(Protocol):
    def initialize(self, frame: GrayImage) -> None: ...

    def classify(self, frame: GrayImage) -> Mask: ...

    def update(
        self,
        frame: GrayImage,
        foreground: Mask,
    ) -> None: ...

    def reset(self) -> None: ...


Postprocessor = Callable[[GrayImage], GrayImage]


class MotionDetector:
    def __init__(
        self,
        model: BackgroundModel,
        *,
        postprocess: Postprocessor | None = lambda frame: median_filter(frame, 3),
    ) -> None:
        self.model = model
        self.postprocess = postprocess
        self.shape: tuple[int, ...] | None = None

    def initialize(self, frame: GrayImage) -> None:
        self.reset()
        self.model.initialize(frame)
        self.shape = frame.shape

    def apply(self, frame: GrayImage) -> GrayImage:
        self._validate_frame(frame)

        # Classification
        foreground = self.model.classify(frame)

        # Model update
        self.model.update(frame, foreground)

        # Postprocessing
        mask = mask2gray(foreground)

        if self.postprocess is not None:
            mask = self.postprocess(mask)

        return mask

    def process_video(
        self,
        video: Iterable[BGRImage],
    ) -> Iterator[BGRImage]:
        for i, frame in enumerate(video):
            gray = BGR2gray(frame)

            if i == 0:
                self.initialize(gray)
                continue

            yield gray2BGR(self.apply(gray))

    def reset(self) -> None:
        self.model.reset()
        self.shape = None

    def _validate_frame(self, frame: GrayImage) -> None:
        if self.shape is None:
            raise RuntimeError("Call initialize() first")

        if frame.shape != self.shape:
            raise ValueError("Frame shape changed")


class BackgroundRepresentation(Protocol):
    def initialize(
        self,
        frame: GrayImage,
        rng: np.random.Generator,
    ) -> None: ...

    def classify(
        self,
        frame: GrayImage,
    ) -> Mask: ...

    def update(
        self,
        ys: Indices,
        xs: Indices,
        values: GrayImage,
        rng: np.random.Generator,
    ) -> None: ...

    def reset(self) -> None: ...
