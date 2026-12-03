"""Crustdata provider (stub).

Reads credentials from the environment and calls the documented
``/person/enrich`` endpoint. Not implemented against the live API in
this skeleton — the dry-run pipeline only uses the ``mock`` provider.

When implementing:

- Auth: ``Authorization: Bearer $CRUSTDATA_API_KEY``
- API version: ``x-api-version: 2025-11-01``
- Identify person by ``linkedin_url`` where available, else by name +
  known employer.
- ``parse`` reads the record's ``updated_at`` plus the current and past
  employment entries into the shape in ``base.PersonRecord``.
- Record cost from the ``X-Credits-Used`` response header, stored as
  ``cost.unit = "credits"``.

Docs: https://docs.crustdata.com/openapi-specs/2025-11-01
"""
from __future__ import annotations

import os
from typing import Any

from .base import PersonRecord


PROVIDER_NAME = "crustdata"

API_BASE = "https://api.crustdata.com"
API_VERSION = "2025-11-01"


def fetch(person: dict, run_date: str, event: dict | None = None) -> dict:
    """Return the raw response envelope from Crustdata's Person Enrich.

    Not implemented. Placeholder so the plug-in discovery in ``collect``
    can register the module.
    """
    _require_api_key()
    raise NotImplementedError(
        "Crustdata fetch is not implemented in this skeleton. "
        "Point at /person/enrich with the LinkedIn URL in "
        "`professional_network_profile_urls`."
    )


def parse(envelope: dict) -> PersonRecord:
    raise NotImplementedError(
        "Crustdata parse is not implemented in this skeleton. "
        "Map basic_profile / experience into base.PersonRecord."
    )


def _require_api_key() -> str:
    key = os.environ.get("CRUSTDATA_API_KEY")
    if not key:
        raise RuntimeError(
            "CRUSTDATA_API_KEY is not set. Export it before running the Crustdata provider."
        )
    return key
