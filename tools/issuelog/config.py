"""Load the project profile (issuelog.ini) and resolve the tracker paths.

The tracker directory is the one that holds issuelog.ini, README.md, GUIDE.md
and the component files. The tools live inside it (tools/issuelog/), so it is
found from this file's own location rather than from the working directory:
the commands work the same wherever they are launched from.
"""

from __future__ import annotations

import configparser
import os
import shlex
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

CONFIG_NAME = "issuelog.ini"

# tools/issuelog/config.py -> parents[0] is tools/issuelog, [1] tools, [2] the tracker.
TRACKER_DIR = Path(__file__).resolve().parents[2]

COORDINATION_MODES = ("locks", "orchestrator")
POC_KINDS = ("source", "probe")


class ConfigError(Exception):
    """The profile is missing, malformed or refers to something unknown."""


@dataclass
class PocKind:
    """How to run the PoC files of one extension."""

    extension: str  # with the dot, e.g. ".py"
    kind: str  # "source": checked against its EXPECT line; "probe": exit 0 means pass
    comment: str  # line-comment marker that introduces the EXPECT line
    command: str  # command template, e.g. "{python} {file}"


@dataclass
class Config:
    tracker: Path
    root: Path
    name: str
    mode: str
    stale_after_hours: float
    build_env: str
    build_candidates: List[str]
    build_marker: str
    timeout: float
    poc_kinds: Dict[str, PocKind] = field(default_factory=dict)
    run_env: Dict[str, str] = field(default_factory=dict)
    env_commands: Dict[str, str] = field(default_factory=dict)
    site_output: str = ""  # where 'il.py site' writes, relative to the tracker
    badge_output: str = ""  # the badge file, relative to the tracker; empty: no badge
    badge_label: str = ""   # left half of the badge; empty: "<name> issues"

    # Well-known locations inside the tracker.
    @property
    def readme(self) -> Path:
        return self.tracker / "README.md"

    @property
    def poc_dir(self) -> Path:
        return self.tracker / "poc"

    @property
    def claims_dir(self) -> Path:
        return self.tracker / "claims"

    @property
    def state_dir(self) -> Path:
        """Results kept between commands (last PoC run); never committed."""
        return self.tracker / "state"


def _split_list(value: str) -> List[str]:
    """Split a comma- or newline-separated value, dropping empty items."""
    items = value.replace("\n", ",").split(",")
    return [item.strip() for item in items if item.strip()]


def load(tracker: Path = TRACKER_DIR) -> Config:
    path = tracker / CONFIG_NAME
    if not path.is_file():
        raise ConfigError(f"{path} not found")

    # interpolation=None: values may contain '%' (Windows variables, printf
    # formats) without configparser trying to expand them.
    # optionxform=str: keep the case of keys, needed for environment variable
    # names in [run.env].
    parser = configparser.ConfigParser(interpolation=None)
    parser.optionxform = str  # type: ignore[assignment]
    try:
        parser.read(path, encoding="utf-8")
    except configparser.Error as exc:
        raise ConfigError(f"{path}: {exc}") from exc

    def get(section: str, key: str, default: str = "") -> str:
        return parser.get(section, key, fallback=default).strip()

    mode = get("coordination", "mode", "locks")
    if mode not in COORDINATION_MODES:
        raise ConfigError(f"[coordination] mode must be one of {', '.join(COORDINATION_MODES)}, not '{mode}'")

    try:
        stale = float(get("coordination", "stale_after_hours", "24"))
        timeout = float(get("poc", "timeout", "30"))
    except ValueError as exc:
        raise ConfigError(f"{path}: {exc}") from exc

    config = Config(
        tracker=tracker,
        root=(tracker / get("project", "root", ".")).resolve(),
        name=get("project", "name", "<Project name>"),
        mode=mode,
        stale_after_hours=stale,
        build_env=get("build", "env"),
        build_candidates=_split_list(get("build", "candidates")),
        build_marker=get("build", "marker"),
        timeout=timeout,
    )

    # Every [poc.<ext>] section describes one kind of PoC file.
    for section in parser.sections():
        if not section.startswith("poc."):
            continue
        extension = "." + section[len("poc."):]
        kind = get(section, "kind", "source")
        if kind not in POC_KINDS:
            raise ConfigError(f"[{section}] kind must be one of {', '.join(POC_KINDS)}, not '{kind}'")
        command = get(section, "command")
        if not command:
            raise ConfigError(f"[{section}] needs a command")
        config.poc_kinds[extension] = PocKind(extension, kind, get(section, "comment", "#"), command)

    config.site_output = get("site", "output", "site")
    # A missing key means the default; a key left empty turns the badge off.
    config.badge_output = get("badge", "output", "badge.svg")
    config.badge_label = get("badge", "label")

    if parser.has_section("run.env"):
        config.run_env = {key: value.strip() for key, value in parser.items("run.env")}
    if parser.has_section("env"):
        config.env_commands = {key: value.strip() for key, value in parser.items("env")}

    return config


def find_build_dir(config: Config) -> Optional[Path]:
    """Return the build directory the PoCs run against, or None if there is none.

    An explicit environment variable wins; otherwise the first candidate that
    holds the marker file (or simply exists, when no marker is configured).
    """
    if config.build_env:
        explicit = os.environ.get(config.build_env)
        if explicit:
            return Path(explicit).resolve()

    for candidate in config.build_candidates:
        directory = (config.root / candidate).resolve()
        target = directory / config.build_marker if config.build_marker else directory
        if target.exists():
            return directory
    return None


def placeholders(config: Config, build: Optional[Path], file: Optional[Path] = None) -> Dict[str, str]:
    """Values available as {name} in command templates and [run.env]."""
    values = {
        "python": sys.executable,
        "root": str(config.root),
        "tracker": str(config.tracker),
        "build": str(build) if build else "",
    }
    if file is not None:
        values["file"] = str(file)
    return values


def expand(template: str, values: Dict[str, str]) -> str:
    try:
        return template.format_map(values)
    except KeyError as exc:
        raise ConfigError(f"unknown placeholder {{{exc.args[0]}}} in '{template}'") from exc


def command_argv(template: str, values: Dict[str, str]) -> List[str]:
    """Turn a command template into an argument list.

    The template is split into words *before* the placeholders are filled in,
    so a path with spaces (common on Windows: C:\\Program Files\\...) stays a
    single argument and never needs quoting. Write paths inside the template
    itself with forward slashes: shlex treats a backslash as an escape.
    """
    return [expand(word, values) for word in shlex.split(template)]
