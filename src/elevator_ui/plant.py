from copy import copy
from typing import Any, Protocol

from elevator_ui.elevator_protocol import ElevatorInputs, ElevatorOutputs
from elevator_ui.gui import ElevatorUI
from simulation_helpers.shared_channel import SharedChannel

FLOORS = 4


class PlantUI(Protocol):
    def setup(self) -> None: ...

    def get_inputs(self) -> ElevatorInputs: ...

    def render(
        self,
        input_state: ElevatorInputs,
        output_state: ElevatorOutputs,
    ) -> None: ...

    def is_running(self) -> bool: ...

    def destroy(self) -> None: ...


class ElevatorPlant:
    def __init__(
        self,
        inputs: SharedChannel[ElevatorInputs],
        outputs: SharedChannel[ElevatorOutputs],
        ui_class: type[PlantUI] = ElevatorUI,
    ) -> None:
        self.inputs = inputs
        self.outputs = outputs
        self.ui = ui_class()

    def run(self):
        try:
            self.ui.setup()
            while self.ui.is_running():
                input_state = self.ui.get_inputs()
                output_state = self.outputs.read()

                # input_state = self.update(input_state, output_state)

                self.inputs.write(input_state)
                self.ui.render(input_state, output_state)
        finally:
            self.ui.destroy()
            self.inputs.write(ElevatorInputs(simulation_stop=True))
            self.inputs.close()
            self.outputs.close()

    @staticmethod
    def update(
        input_state: ElevatorInputs, output_state: ElevatorOutputs
    ) -> ElevatorInputs:
        input_state = input_state.replace(
            current_floor=output_state.target_floor,
        )
        return input_state
