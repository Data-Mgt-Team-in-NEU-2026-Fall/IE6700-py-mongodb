"""The server version gate: MongoDB 6.0 or newer, checked without a server."""

from __future__ import annotations

import pytest

from ie6700_mongo.db import UnsupportedServerError, check_server_version


@pytest.mark.parametrize("version", ["8.0.38", "6.0.0", "7.0.14", "8.0.0-rc1"])
def test_supported_versions_pass(version):
    check_server_version(version)


@pytest.mark.parametrize("version", ["4.4.29", "5.0.1"])
def test_old_server_is_rejected_and_the_requirement_is_named(version):
    with pytest.raises(UnsupportedServerError) as info:
        check_server_version(version)
    assert version in str(info.value)
    assert "MongoDB 6.0" in str(info.value)
    assert "8.0" in str(info.value)


@pytest.mark.parametrize("version", ["", "unknown", "x.y"])
def test_unreadable_version_is_rejected(version):
    with pytest.raises(UnsupportedServerError):
        check_server_version(version)
