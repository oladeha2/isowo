"""Boilerplate unit test to verify the test suite runs."""

from src.core.settings import Settings


def test_settings_defaults():
    s = Settings(
        MONGODB_URL="mongodb://localhost:27017/test",
        REDIS_URL="redis://localhost:6379/0",
    )
    assert s.APP_NAME == "isowo"
    assert s.FPL_BASE_URL == "https://fantasy.premierleague.com/api"
