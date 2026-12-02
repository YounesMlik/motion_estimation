from time import sleep

from elevator_ui.elevator_protocol import ElevatorInputs, ElevatorOutputs
from simulation_helpers.shared_channel import SharedChannel


class InputManager:
    def __init__(
        self,
        inputs: SharedChannel[ElevatorInputs],
        outputs: SharedChannel[ElevatorOutputs],
    ) -> None:
        self.inputs = inputs
        self.outputs = outputs

        self.hall_up = 0
        self.hall_down = 0
        self.cabin = 0

    def read_inputs(self) -> None:
        input_state = self.inputs.read()
        self.hall_up |= input_state.hall_up_raw
        self.hall_down |= input_state.hall_down_raw
        self.cabin |= input_state.cabin_raw

    def write_outputs(self) -> None:
        self.outputs.write(
            ElevatorOutputs(
                hall_up_requests=self.hall_up,
                hall_down_requests=self.hall_down,
                cabin_requests=self.cabin,
            )
        )

    def update(self) -> None:
        self.read_inputs()
        self.write_outputs()


def run(input_path: str, output_path: str) -> None:
    inputs = SharedChannel.attach(input_path, ElevatorInputs)
    outputs = SharedChannel.attach(output_path, ElevatorOutputs)

    try:
        manager = InputManager(inputs, outputs)

        while True:
            manager.update()
            sleep(0.01)

    finally:
        inputs.close()
        outputs.close()
