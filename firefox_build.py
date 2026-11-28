"""Shared Firefox checkout checks for Mercury build commands."""

# Copyright (c) 2026 Alex313031 and gz83.

import json
import os
import re
import subprocess
from pathlib import Path

from bootstrap import (
    default_source_directory,
    git_output,
    mach_command,
    native_path,
    target_platform,
)


def configured_checkout() -> Path:
    """Return the configured, validated Firefox checkout."""
    source_value = os.environ.get("MOZ_SRC_DIR") or default_source_directory(
        target_platform([])
    )
    os.environ["MOZ_SRC_DIR"] = source_value
    source_directory = native_path(source_value)
    mach = source_directory / "mach"
    executable = mach.is_file() and (
        os.name == "nt" or os.access(str(mach), os.X_OK)
    )
    inside_work_tree = git_output(
        [
            "-c",
            "core.fsmonitor=false",
            "-C",
            str(source_directory),
            "rev-parse",
            "--is-inside-work-tree",
        ],
        stderr=subprocess.DEVNULL,
    )
    if not executable or inside_work_tree != "true":
        raise ValueError(
            f"Firefox checkout not found at {source_value}. "
            "Run ./bootstrap.py and ./setup.py first."
        )
    return source_directory


def configured_build_id(source_directory: Path) -> str | None:
    """Read the build ID from the object directory selected by Firefox."""
    result = subprocess.check_output(
        mach_command(["environment", "--format", "json"]), cwd=source_directory
    )
    object_directory = native_path(json.loads(result)["topobjdir"])
    header = object_directory / "buildid.h"
    try:
        contents = header.read_text(encoding="ascii")
    except FileNotFoundError:
        return None
    match = re.fullmatch(r"#define MOZ_BUILDID ([0-9]{14})\s*", contents)
    if match is None:
        raise ValueError(f"Unable to read the Firefox build ID from {header}.")
    return match[1]
