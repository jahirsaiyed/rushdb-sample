"""Pytest configuration: set required env vars before any module imports."""

import os

# Set required env vars before pydantic-settings tries to validate them.
# These are dummy values used only for unit tests — no live services are contacted.
os.environ.setdefault("COMPASS_API_KEY", "test-compass-dummy")
os.environ.setdefault("RUSHDB_API_TOKEN", "test-token-dummy")
os.environ.setdefault("RUSHDB_URL", "https://api.rushdb.com")
