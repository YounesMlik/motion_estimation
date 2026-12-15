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
    profiling: bool = False,
) -> None:
    test_dir = Path(test_dir).resolve()
    build_dir = Path(build_dir).resolve()
    BUILD_ARGS = {
        "ghdl": ["--std=08", "-O2"],
        "nvc": [],
    }
    TEST_ARGS = {
        "ghdl": ["--std=08", "-O2", f"--workdir={build_dir}"],
        "nvc": [],
    }
    ELAB_ARGS = {
        "ghdl": [],
        "nvc": [],
    }

    env = dict(extra_env or {})

    if profiling:
        env["COCOTB_ENABLE_PROFILING"] = "1"

    runner = get_runner(simulator)

    runner.build(
        sources=[Path(source).resolve() for source in sources],
        hdl_toplevel=top_level,
        build_dir=build_dir,
        build_args=BUILD_ARGS.get(simulator, []),
        waves=False,
    )

    runner.test(
        test_module=test_module,
        hdl_toplevel=top_level,
        build_dir=build_dir,
        test_dir=test_dir,
        test_args=TEST_ARGS.get(simulator, []),
        elab_args=ELAB_ARGS.get(simulator, []),
        extra_env=env,
        waves=False,
    )
