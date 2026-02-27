"""Pytest fixtures for commitment tracker tests."""

import pytest

from commitctl.services import CommitmentService


@pytest.fixture
def db_path(tmp_path) -> str:
    """Use temp file - :memory: creates new DB per connection."""
    return str(tmp_path / "test.db")


@pytest.fixture
def service(db_path: str) -> CommitmentService:
    """CommitmentService with test database."""
    return CommitmentService(db_path=db_path)
