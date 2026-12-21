from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy import ndimage

from motion_detection.utils import BackgroundRepresentation, Indices
from motion_estimation.types import BGRImage, GrayImage, Mask

type Update = tuple[
    Mask,  # mask
    Indices,  # destination rows
    Indices,  # destination columns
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

        self.step = 0

    def initialize(self, frame: GrayImage) -> None:
        self.background.initialize(frame)
        self.step = 0

    def classify(self, frame: GrayImage) -> Mask:
        return self.background.classify(frame)

    def update(
        self,
        frame: GrayImage,
        foreground: Mask,
    ) -> None:
        update = self._generate_update(~foreground)
        self._apply_update(update, frame)

        self.step = (self.step + 1) % (self.config.subsampling_factor * len(OFFSETS))

    def _generate_update(
        self,
        background: Mask,
    ) -> Update:
        h, w = background.shape
        ys, xs = np.indices(background.shape)

        factor = self.config.subsampling_factor
        phase = self.step % factor

        selected = background & grid_sampler(background.shape, factor, phase)

        dy, dx = self._choose_neighbor()

        ny, nx = ys + dy, xs + dx

        valid = selected & ((ny >= 0) & (ny < h) & (nx >= 0) & (nx < w))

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
        )

    def _choose_neighbor(self):
        index = (self.step // self.config.subsampling_factor) % len(OFFSETS)

        return OFFSETS[index]

    def reset(self) -> None:
        self.background.reset()
        self.step = 0


def grid_sampler(
    shape: tuple[int, int],
    factor: int,
    phase: int,
) -> Mask:
    if factor < 1 or factor & (factor - 1):
        raise ValueError("factor must be a power of two")

    ys, xs = np.ogrid[: shape[0], : shape[1]]
    indices = np.zeros(shape, dtype=np.intp)

    for i in range(factor.bit_length() - 1):
        coordinates = xs if i % 2 == 0 else ys
        indices |= ((coordinates >> (i // 2)) & 1) << i

    return Mask(indices == phase)
