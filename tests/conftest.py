"""Root conftest: shared session-scoped fixtures."""

import pytest

_ENV_URLS = {
    "local": "http://localhost:8009",
}


def pytest_addoption(parser: pytest.Parser) -> None:
    """Add CLI options for test configuration."""
    parser.addoption(
        "--env",
        action="store",
        default="local",
        choices=list(_ENV_URLS),
        help="Target environment for integration tests",
    )


@pytest.fixture(scope="session")
def env(request: pytest.FixtureRequest) -> str:
    """Return the selected test environment."""
    return request.config.getoption("--env")


@pytest.fixture(scope="session")
def base_url(env: str) -> str:
    """Return the base URL for the selected environment."""
    return _ENV_URLS[env]
