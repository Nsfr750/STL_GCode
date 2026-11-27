"""
Project file support for the STL to GCode Converter.

A project file (``.stlproj``) is a self-contained JSON document that stores
everything needed to restore a working session:

- all slicer/application settings
- the path of the STL model being worked on
- optionally the generated G-code (embedded, so the project stays
  self-contained and portable)

The format is versioned so future releases can migrate old projects.
"""

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from scripts.logger import get_logger
from scripts.version import __version__

logger = get_logger(__name__)

# Project file identification and versioning
PROJECT_FORMAT = "STL_GCode Project"
PROJECT_FORMAT_VERSION = 1
PROJECT_FILE_EXTENSION = ".stlproj"
PROJECT_FILE_FILTER = f"STL GCode Project (*{PROJECT_FILE_EXTENSION});;All Files (*)"


class ProjectFileError(Exception):
    """Raised when a project file cannot be read or is invalid."""


@dataclass
class Project:
    """
    Contents of a project file.

    Attributes:
        settings: All slicer/application settings as a dictionary
        stl_file: Path to the STL model (absolute or project-relative)
        gcode: Generated G-code content embedded in the project, if saved
        gcode_file: Path to an external G-code file, if the user saved one
        app_version: Application version that wrote the project
        created: ISO-8601 creation timestamp
        format_version: Project file format version for future migrations
    """

    settings: Dict[str, Any] = field(default_factory=dict)
    stl_file: Optional[str] = None
    gcode: Optional[str] = None
    gcode_file: Optional[str] = None
    app_version: str = __version__
    created: str = ""
    format_version: int = PROJECT_FORMAT_VERSION


def validate_project(data: Dict[str, Any]) -> List[str]:
    """
    Validate a decoded project document.

    Args:
        data: Parsed JSON content of a project file

    Returns:
        List of validation error messages (empty when valid)
    """
    errors: List[str] = []

    if not isinstance(data, dict):
        return ["Project file does not contain a JSON object"]

    if data.get("format") != PROJECT_FORMAT:
        errors.append(f"Not a {PROJECT_FORMAT} file (format={data.get('format')!r})")

    version = data.get("format_version")
    if not isinstance(version, int) or version < 1:
        errors.append(f"Invalid format_version: {version!r}")
    elif version > PROJECT_FORMAT_VERSION:
        errors.append(
            f"Project format version {version} is newer than supported "
            f"version {PROJECT_FORMAT_VERSION}"
        )

    settings = data.get("settings")
    if settings is None:
        errors.append("Missing 'settings' section")
    elif not isinstance(settings, dict):
        errors.append("'settings' must be a JSON object")

    if "gcode" in data and not isinstance(data["gcode"], (str, type(None))):
        errors.append("'gcode' must be a string")

    return errors


def save_project(
    file_path: Union[str, os.PathLike],
    settings: Dict[str, Any],
    stl_file: Optional[str] = None,
    gcode: Optional[str] = None,
    gcode_file: Optional[str] = None,
    extra_metadata: Optional[Dict[str, Any]] = None,
) -> Path:
    """
    Write a project file.

    Args:
        file_path: Destination path; the .stlproj extension is appended
            when missing
        settings: All settings to store in the project
        stl_file: Path to the currently loaded STL model
        gcode: Generated G-code content to embed (omit for large files)
        gcode_file: Path to an externally saved G-code file
        extra_metadata: Optional extra keys merged into the document

    Returns:
        Path of the written project file

    Raises:
        ProjectFileError: When the file cannot be written
    """
    path = Path(file_path)
    if path.suffix.lower() != PROJECT_FILE_EXTENSION:
        path = path.with_suffix(PROJECT_FILE_EXTENSION)

    document: Dict[str, Any] = {
        "format": PROJECT_FORMAT,
        "format_version": PROJECT_FORMAT_VERSION,
        "app_version": __version__,
        "created": datetime.now(timezone.utc).isoformat(),
        "stl_file": str(stl_file) if stl_file else None,
        "gcode_file": str(gcode_file) if gcode_file else None,
        "settings": settings or {},
    }
    if gcode:
        document["gcode"] = gcode
    if extra_metadata:
        document["metadata"] = extra_metadata

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(document, f, indent=2, ensure_ascii=False)
    except OSError as e:
        raise ProjectFileError(f"Could not write project file: {e}") from e

    logger.info(f"Project saved to {path}")
    return path


def load_project(file_path: Union[str, os.PathLike]) -> Project:
    """
    Read a project file.

    Args:
        file_path: Path of the .stlproj file

    Returns:
        Project with settings, file references and embedded G-code

    Raises:
        ProjectFileError: When the file is missing, unreadable or invalid
    """
    path = Path(file_path)

    if not path.exists():
        raise ProjectFileError(f"Project file not found: {path}")

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ProjectFileError(f"Invalid project file (not JSON): {e}") from e
    except OSError as e:
        raise ProjectFileError(f"Could not read project file: {e}") from e

    errors = validate_project(data)
    if errors:
        raise ProjectFileError("Invalid project file: " + "; ".join(errors))

    # Resolve a project-relative STL path against the project directory
    stl_file = data.get("stl_file")
    if stl_file and not os.path.isabs(stl_file):
        stl_file = str((path.parent / stl_file).resolve())

    gcode_file = data.get("gcode_file")
    if gcode_file and not os.path.isabs(gcode_file):
        gcode_file = str((path.parent / gcode_file).resolve())

    logger.info(
        f"Project loaded from {path} "
        f"(created {data.get('created', 'unknown')}, "
        f"app {data.get('app_version', 'unknown')})"
    )

    return Project(
        settings=data.get("settings") or {},
        stl_file=stl_file,
        gcode=data.get("gcode"),
        gcode_file=gcode_file,
        app_version=data.get("app_version", ""),
        created=data.get("created", ""),
        format_version=data.get("format_version", PROJECT_FORMAT_VERSION),
    )
