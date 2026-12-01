from .communication import SharedChannel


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
            self.hall_up,
            self.hall_down,
            self.cabin,
        )

    def update(self) -> None:
        self.read_inputs()
        self.write_outputs()


def run(inputs: SharedChannel, outputs: SharedChannel) -> None:
    from time import sleep

    manager = InputManager(inputs, outputs)

    while True:
        manager.update()
        sleep(0.01)
