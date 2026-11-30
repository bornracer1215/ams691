import pytest

from dop.sandbox import backend

# name kept from when podman was the only backend
requires_podman = pytest.mark.skipif(
    backend() is None, reason="neither podman nor docker installed"
)
