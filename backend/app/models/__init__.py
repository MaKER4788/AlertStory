"""Database models package.

All model modules are imported here so that SQLAlchemy's mapper registry is
fully populated (with all cross-table relationships resolved) before
``Base.metadata.create_all()`` is called.
"""

from . import (  # noqa: F401  (imported to populate the mapper registry)
    alert,
    dataset,
    incident,
    incident_alert,
    evidence,
    incident_summary,
)

__all__ = [
    "alert",
    "dataset",
    "incident",
    "incident_alert",
    "evidence",
    "incident_summary",
]
