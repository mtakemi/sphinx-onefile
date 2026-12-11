from pathlib import Path

import pytest

# Sphinx 公式のテスト用 fixture (app, warning など) を使う
pytest_plugins = ("sphinx.testing.fixtures",)


@pytest.fixture(scope="session")
def rootdir() -> Path:
    # @pytest.mark.sphinx(testroot="basic") → tests/roots/test-basic
    return Path(__file__).parent / "roots"
