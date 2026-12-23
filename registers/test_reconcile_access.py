"""Regression tests for portfolio reconciliation access semantics."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from reconcile_portfolio import _is_private_access_denial  # noqa: E402


def test_private_repository_404_is_unverifiable_not_missing() -> None:
    assert _is_private_access_denial({"visibility": "private"}, "HTTP 404")


def test_private_repository_403_is_unverifiable_not_missing() -> None:
    assert _is_private_access_denial({"visibility": "private"}, "HTTP 403")


def test_public_repository_404_remains_a_missing_repository_finding() -> None:
    assert not _is_private_access_denial({"visibility": "public"}, "HTTP 404")


def test_private_repository_transport_failure_is_not_suppressed() -> None:
    assert not _is_private_access_denial({"visibility": "private"}, "timeout")


def test_unclassified_visibility_does_not_suppress_r2() -> None:
    assert not _is_private_access_denial({}, "HTTP 404")
