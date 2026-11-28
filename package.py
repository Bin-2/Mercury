#!/usr/bin/env python3

"""Package Mercury with Firefox's native platform workflow."""

# Copyright (c) 2026 Alex313031 and gz83.

import os
import subprocess
import sys

from bootstrap import mach_command, run
from firefox_build import configured_build_id, configured_checkout


HELP = """Package Mercury with Firefox's native platform packaging workflow.

Usage: ./package.py

Firefox selects the output for the configured target: an XZ archive on Linux,
a DMG on macOS, or a ZIP and full installer on Windows. `mach package` prints
the exact output path. Set MOZ_MAKE_FLAGS to control make parallelism.
"""


def package() -> None:
    source_directory = configured_checkout()
    environment = os.environ.copy()
    build_id = configured_build_id(source_directory)
    if build_id is not None:
        environment["MOZ_BUILD_DATE"] = build_id
    print("Packaging Mercury with Firefox mach...", flush=True)
    run(mach_command(["package", "--verbose"]), cwd=source_directory, env=environment)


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
        package()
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
