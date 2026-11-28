#!/usr/bin/env python3

"""Build Mercury in the configured Firefox checkout."""

# Copyright (c) 2026 Alex313031 and gz83.

from datetime import datetime, timedelta, timezone
import os
import subprocess
import sys

from bootstrap import mach_command, run
from firefox_build import configured_build_id, configured_checkout


HELP = """Build Mercury with Firefox's native build workflow.

Usage: ./build.py

Set MOZ_MAKE_FLAGS=-jN to control make parallelism.

Environment variables:
  MOZ_SRC_DIR     Firefox checkout prepared by setup.py
  MOZ_MAKE_FLAGS  Flags passed by Firefox to the underlying make process
  MOZ_BUILD_DATE  Optional 14-digit YYYYMMDDhhmmss build ID override
"""


def next_build_id(previous: str | None) -> str:
    timestamp_format = "%Y%m%d%H%M%S"
    timestamp = datetime.now(timezone.utc).strftime(timestamp_format)
    if previous is not None and previous >= timestamp:
        following = datetime.strptime(previous, timestamp_format) + timedelta(seconds=1)
        return following.strftime(timestamp_format)
    return timestamp


def build() -> None:
    source_directory = configured_checkout()
    environment = os.environ.copy()
    build_id = environment.get("MOZ_BUILD_DATE") or next_build_id(
        configured_build_id(source_directory)
    )
    if len(build_id) != 14 or not build_id.isascii() or not build_id.isdecimal():
        raise ValueError("MOZ_BUILD_DATE must contain 14 digits.")
    environment["MOZ_BUILD_DATE"] = build_id
    print(f"Building Mercury with build ID {build_id}...", flush=True)
    run(mach_command(["build", "-v"]), cwd=source_directory, env=environment)
    print("\nBuild completed.")
    print("Run ./package.py to generate installation packages.")


def main() -> int:
    arguments = sys.argv[1:]
    if arguments in (["-h"], ["--help"]):
        print(HELP, end="")
        return 0
    if arguments:
        print(f"Unknown option: {arguments[0]}", file=sys.stderr)
        print(HELP, end="", file=sys.stderr)
        return 2

    try:
        build()
    except subprocess.CalledProcessError as error:
        return error.returncode or 1
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
