"""
Simple version control for G-code files.

Stores timestamped snapshots of saved G-code files in a ``.gcode_versions``
directory next to the file, with a JSON index tracking each version.
"""

import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from scripts.logger import get_logger

logger = get_logger(__name__)

# Name of the directory holding versioned snapshots
VERSIONS_DIR = ".gcode_versions"

# Maximum number of versions kept per file (oldest are pruned)
MAX_VERSIONS = 20


class GCodeVersionStore:
    """
    Snapshot-based version store for G-code files.

    For a file ``output.gcode``, snapshots are stored in
    ``.gcode_versions/output/v001_20260115_143000.gcode`` alongside an
    ``index.json`` describing each version.
    """

    def __init__(self, file_path: str):
        """
        Args:
            file_path: Path of the G-code file being versioned.
        """
        self.file_path = Path(file_path)
        self.store_dir = self.file_path.parent / VERSIONS_DIR / self.file_path.stem
        self.index_file = self.store_dir / "index.json"

    # ------------------------------------------------------------------
    # Index helpers
    # ------------------------------------------------------------------
    def _load_index(self) -> List[Dict]:
        """Load the version index (list of version metadata dicts)."""
        if not self.index_file.exists():
            return []
        try:
            with open(self.index_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data.get("versions", [])
        except (OSError, json.JSONDecodeError) as e:
            logger.error(f"Error reading version index: {e}")
            return []

    def _save_index(self, versions: List[Dict]) -> None:
        """Persist the version index."""
        with open(self.index_file, "w", encoding="utf-8") as f:
            json.dump({"file": self.file_path.name, "versions": versions}, f, indent=2)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def list_versions(self) -> List[Dict]:
        """
        Return metadata for all stored versions, oldest first.

        Each entry contains ``version`` (int), ``timestamp`` (ISO str),
        ``filename`` (snapshot file name), ``size`` (bytes) and
        ``path`` (absolute path of the snapshot).
        """
        versions = self._load_index()
        for v in versions:
            v["path"] = str(self.store_dir / v["filename"])
        return versions

    def latest_version(self) -> Optional[Dict]:
        """Return the newest version entry, or None if there are none."""
        versions = self.list_versions()
        return versions[-1] if versions else None

    def next_version_number(self) -> int:
        """Return the version number the next snapshot will receive."""
        versions = self._load_index()
        return (versions[-1]["version"] + 1) if versions else 1

    def save_version(self, label: str = "") -> Optional[Dict]:
        """
        Snapshot the current G-code file into the version store.

        Args:
            label: Optional human-readable note stored with the version.

        Returns:
            The created version entry, or None if the file does not exist.
        """
        if not self.file_path.exists():
            logger.warning(f"Cannot version missing file: {self.file_path}")
            return None

        try:
            self.store_dir.mkdir(parents=True, exist_ok=True)
            versions = self._load_index()
            number = (versions[-1]["version"] + 1) if versions else 1
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"v{number:03d}_{stamp}{self.file_path.suffix}"
            dest = self.store_dir / filename
            shutil.copy2(self.file_path, dest)

            entry = {
                "version": number,
                "timestamp": datetime.now().isoformat(timespec="seconds"),
                "filename": filename,
                "size": dest.stat().st_size,
                "label": label,
            }
            versions.append(entry)

            # Prune oldest versions beyond the retention limit
            while len(versions) > MAX_VERSIONS:
                old = versions.pop(0)
                try:
                    (self.store_dir / old["filename"]).unlink()
                except OSError:
                    pass

            self._save_index(versions)
            logger.info(f"Saved version {number} of {self.file_path.name}")
            return entry
        except OSError as e:
            logger.error(f"Error saving version of {self.file_path}: {e}")
            return None

    def get_version_path(self, version: int) -> Optional[Path]:
        """
        Return the path of a specific version's snapshot file.

        Args:
            version: Version number (1-based)

        Returns:
            Path to the snapshot, or None if not found.
        """
        for v in self._load_index():
            if v["version"] == version:
                path = self.store_dir / v["filename"]
                return path if path.exists() else None
        return None

    def restore_version(self, version: int) -> bool:
        """
        Restore the G-code file to a previous version.

        A snapshot of the current file is taken first so the restore
        is itself versioned and reversible.

        Args:
            version: Version number to restore

        Returns:
            True on success
        """
        src = self.get_version_path(version)
        if src is None:
            logger.warning(f"Version {version} not found for {self.file_path}")
            return False
        try:
            # Keep the pre-restore state recoverable
            self.save_version(label=f"pre-restore v{version}")
            shutil.copy2(src, self.file_path)
            logger.info(f"Restored {self.file_path.name} to version {version}")
            return True
        except OSError as e:
            logger.error(f"Error restoring version {version}: {e}")
            return False

    def diff_versions(self, v1: int, v2: int) -> List[str]:
        """
        Return a unified diff between two stored versions.

        Args:
            v1: Older version number
            v2: Newer version number

        Returns:
            Diff lines, or empty list on failure.
        """
        import difflib

        p1, p2 = self.get_version_path(v1), self.get_version_path(v2)
        if p1 is None or p2 is None:
            return []
        try:
            a = p1.read_text(encoding="utf-8", errors="replace").splitlines(
                keepends=True
            )
            b = p2.read_text(encoding="utf-8", errors="replace").splitlines(
                keepends=True
            )
            return list(difflib.unified_diff(a, b, fromfile=f"v{v1}", tofile=f"v{v2}"))
        except OSError as e:
            logger.error(f"Error diffing versions: {e}")
            return []
