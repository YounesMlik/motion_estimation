from dataclasses import dataclass

import numpy as np

from motion_estimation.types import GrayImage, Mask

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
class SimpleViBeConfig:
    radius: float = 20.0
    subsampling_factor: int = 16

    def __post_init__(self) -> None:
        if not self.radius > 0:
            raise ValueError("radius must be positive")

        factor = self.subsampling_factor

        if factor < 1 or factor & (factor - 1):
            raise ValueError("subsampling_factor must be a power of two")


class SimpleViBeModel:
    def __init__(
        self,
        config: SimpleViBeConfig | None = None,
    ):
        self.config = config or SimpleViBeConfig()
        self.sample: GrayImage | None = None
        self.step = 0

    def initialize(self, frame: GrayImage) -> None:
        self.sample = frame.copy()
        self.step = 0

    def classify(self, frame: GrayImage) -> Mask:
        sample = self._get_sample()

        diff = np.maximum(sample, frame) - np.minimum(sample, frame)

        return Mask(diff >= self.config.radius)

    def update(
        self,
        frame: GrayImage,
        foreground: Mask,
    ) -> None:
        sample = self._get_sample()
        h, w = frame.shape

        factor = self.config.subsampling_factor
        phase = self.step % factor

        selected = ~foreground & grid_sampler(frame.shape, factor, phase)

        ys, xs = np.nonzero(selected)

        dy, dx = OFFSETS[self.step // factor]

        ny, nx = ys + dy, xs + dx

        valid = (ny >= 0) & (ny < h) & (nx >= 0) & (nx < w)

        sample[ny[valid], nx[valid]] = frame[ys[valid], xs[valid]]

        self.step = (self.step + 1) % (factor * len(OFFSETS))

    def _get_sample(self) -> GrayImage:
        if self.sample is None:
            raise RuntimeError("Background not initialized")

        return self.sample

    def reset(self) -> None:
        self.sample = None
        self.step = 0


def raster_sampler(
    shape: tuple[int, int],
    factor: int,
    phase: int,
) -> Mask:
    _, w = shape
    ys, xs = np.ogrid[: shape[0], : shape[1]]

    return Mask((ys * w + xs) % factor == phase)


def diagonal_sampler(
    shape: tuple[int, int],
    factor: int,
    phase: int,
) -> Mask:
    ys, xs = np.ogrid[: shape[0], : shape[1]]

    return Mask((ys + xs) % factor == phase)


def grid_sampler(
    shape: tuple[int, int],
    factor: int,
    phase: int,
) -> Mask:
    ys, xs = np.ogrid[: shape[0], : shape[1]]
    indices = np.zeros(shape, dtype=np.intp)

    for i in range(factor.bit_length() - 1):
        coordinates = xs if i % 2 == 0 else ys
        indices |= ((coordinates >> (i // 2)) & 1) << i

    return Mask(indices == phase)
