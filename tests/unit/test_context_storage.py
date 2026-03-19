"""Tests for context storage."""

import tempfile
from pathlib import Path

from src.infrastructure.context.storage import ContextStorage


def test_write_and_read():
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = ContextStorage(Path(tmpdir))
        storage.write("US", "US-001", "# User Story 001\nAs a user...")
        content = storage.read("US", "US-001")
        assert content is not None
        assert "User Story 001" in content


def test_read_nonexistent():
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = ContextStorage(Path(tmpdir))
        assert storage.read("US", "NONEXISTENT") is None


def test_list_docs():
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = ContextStorage(Path(tmpdir))
        storage.write("US", "US-001", "Story 1")
        storage.write("US", "US-002", "Story 2")
        docs = storage.list_docs("US")
        assert len(docs) == 2
        assert "US-001" in docs
        assert "US-002" in docs


def test_delete():
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = ContextStorage(Path(tmpdir))
        storage.write("ADR", "ADR-001", "Decision 1")
        assert storage.delete("ADR", "ADR-001")
        assert storage.read("ADR", "ADR-001") is None


def test_type_directory_mapping():
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = ContextStorage(Path(tmpdir))
        path = storage.write("ADR", "ADR-001", "Decision")
        assert "adrs" in str(path)

        path = storage.write("US", "US-001", "Story")
        assert "requirements" in str(path)
