import numpy as np

from motion_estimation.types import GrayImage, Mask


class FrameDifferenceModel:
    def __init__(self, threshold: int = 20):
        self.threshold = threshold
        self.previous_frame: GrayImage | None = None

    def initialize(self, frame: GrayImage) -> None:
        self.previous_frame = frame.copy()

    def classify(self, frame: GrayImage) -> Mask:
        if self.previous_frame is None:
            raise RuntimeError("Model not initialized")

        diff = (
            np.maximum(frame, self.previous_frame)
            - np.minimum(frame, self.previous_frame)
        )

        return diff > self.threshold

    def update(
        self,
        frame: GrayImage,
        foreground: Mask,
    ) -> None:
        self.previous_frame = frame.copy()

    def reset(self) -> None:
        self.previous_frame = None