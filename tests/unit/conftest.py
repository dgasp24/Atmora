"""Prevent accidental HTTP in unit tests, including when a regression exists."""
import pytest
import requests

@pytest.fixture(autouse=True)
def forbid_unmocked_http(monkeypatch):
    def fail(*args, **kwargs):
        pytest.fail("Unexpected real HTTP request during a unit test")
    monkeypatch.setattr(requests, "get", fail)
