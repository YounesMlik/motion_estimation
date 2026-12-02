from collections.abc import Mapping, Sequence
from pathlib import Path

from cocotb_tools.runner import get_runner


def simulate(
    top_level: str,
    sources: Sequence[str | Path],
    test_module: str,
    *,
    test_dir: str | Path = "tests",
    build_dir: str | Path = "build",
    simulator: str = "ghdl",
    extra_env: Mapping[str, str] | None = None,
) -> None:
    test_dir = Path(test_dir).resolve()
    build_dir = Path(build_dir).resolve()

    runner = get_runner(simulator)

    runner.build(
        sources=[Path(source).resolve() for source in sources],
        hdl_toplevel=top_level,
        build_dir=build_dir,
        build_args=["--std=08"],
    )

    runner.test(
        test_module=test_module,
        hdl_toplevel=top_level,
        build_dir=build_dir,
        test_dir=test_dir,
        test_args=[
            "--std=08",
            f"--workdir={build_dir}",
        ],
        extra_env=dict(extra_env or {}),
    )
