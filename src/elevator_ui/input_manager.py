from time import sleep

from simulation_helpers.shared_channel import SharedChannel


class InputManager:
    def __init__(
        self,
        inputs: SharedChannel,
        outputs: SharedChannel,
    ) -> None:
        self.inputs = inputs
        self.outputs = outputs

        self.hall_up = 0
        self.hall_down = 0
        self.cabin = 0

    def read_inputs(self) -> None:
        hall_up, hall_down, cabin = self.inputs.read()
        self.hall_up |= hall_up
        self.hall_down |= hall_down
        self.cabin |= cabin

    def write_outputs(self) -> None:
        self.outputs.write(
            [
                self.hall_up,
                self.hall_down,
                self.cabin,
            ]
        )

    def update(self) -> None:
        self.read_inputs()
        self.write_outputs()


def run(input_path: str, output_path: str) -> None:
    inputs = SharedChannel.attach(input_path, 3)
    outputs = SharedChannel.attach(output_path, 3)

    try:
        manager = InputManager(inputs, outputs)

        while True:
            manager.update()
            sleep(0.01)

    finally:
        inputs.close()
        outputs.close()
