from multiprocessing import Process

from .communication import SharedChannel
from .gui import ElevatorUI
from .input_manager import run as run_input_manager


def main() -> None:
    inputs = SharedChannel(3)
    outputs = SharedChannel(3)

    simulation = Process(
        target=run_input_manager,
        args=(inputs, outputs),
    )

    simulation.start()

    try:
        ui = ElevatorUI(inputs, outputs)
        ui.run()

    finally:
        if simulation.is_alive():
            simulation.terminate()

        simulation.join()


if __name__ == "__main__":
    main()
