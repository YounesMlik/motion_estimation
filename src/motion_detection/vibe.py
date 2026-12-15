from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import NDArray
from scipy import ndimage

from motion_detection.utils import BackgroundRepresentation, Indices
from motion_estimation.types import BGRImage, GrayImage, Mask

type Image = NDArray[np.uint8]
type Samples = NDArray[np.uint8]  # (N, H, W)

type Update = tuple[
    np.ndarray,  # mask
    np.ndarray,  # destination rows
    np.ndarray,  # destination columns
]

OFFSETS = np.array(
    [
        [-1, -1],
        [-1, 0],
        [-1, 1],
        [0, -1],
        [0, 0],
        [0, 1],
        [1, -1],
        [1, 0],
        [1, 1],
    ]
)


@dataclass(frozen=True, slots=True)
class ViBeConfig:
    subsampling_factor: int = 16

    def __post_init__(self) -> None:
        if self.subsampling_factor < 1:
            raise ValueError("subsampling_factor must be positive")


class ViBeModel[T: BackgroundRepresentation]:
    def __init__(
        self,
        background: T,
        config: ViBeConfig | None = None,
        *,
        seed: int | None = None,
    ):
        self.background = background
        self.config = config or ViBeConfig()
        self.seed = seed
        self.rng = np.random.default_rng(seed)

    def initialize(self, frame: GrayImage) -> None:
        self.background.initialize(frame, self.rng)

    def classify(self, frame: GrayImage) -> Mask:
        return self.background.classify(frame)

    def update(
        self,
        frame: GrayImage,
        foreground: Mask,
    ) -> None:
        update = self._generate_update(~foreground)
        self._apply_update(update, frame)

    def _generate_update(
        self,
        background: Mask,
    ) -> Update:
        h, w = background.shape
        ys, xs = np.indices(background.shape)

        selected = background & (
            self.rng.integers(
                self.config.subsampling_factor,
                size=background.shape,
            )
            == 0
        )

        dy, dx = self._choose_random_neighbor(background.shape)

        ny, nx = ys + dy, xs + dx

        valid = selected & (ny >= 0) & (ny < h) & (nx >= 0) & (nx < w)

        return valid, ny, nx

    def _apply_update(
        self,
        update: Update,
        frame: GrayImage,
    ) -> None:
        mask, ys, xs = update

        self.background.update(
            ys[mask],
            xs[mask],
            GrayImage(frame[mask]),
            self.rng,
        )

    def _choose_random_neighbor(
        self,
        shape: tuple[int, ...],
    ):
        return OFFSETS[self.rng.integers(len(OFFSETS), size=shape)].transpose(2, 0, 1)

    def reset(self) -> None:
        self.background.reset()
        self.rng = np.random.default_rng(self.seed)
