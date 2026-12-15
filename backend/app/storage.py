"""Where uploaded files live on disk.

Files are kept under a per-organization folder so one tenant's evidence can be
backed up, exported or deleted without touching another's:

    <storage_dir>/org_<org_id>/<engagement_id>/<control_id>/<sha16>_<filename>

Existing rows keep whatever absolute path they were written with, so files stored
before this layout still open normally.
"""
from pathlib import Path

from .config import get_settings

settings = get_settings()


def engagement_dir(org_id: int, engagement_id: int) -> Path:
    return Path(settings.storage_dir) / f"org_{org_id}" / str(engagement_id)


def control_dir(org_id: int, engagement_id: int, control_id: int) -> Path:
    return engagement_dir(org_id, engagement_id) / str(control_id)
