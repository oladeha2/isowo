"""Application-wide enumerations."""

from enum import StrEnum


class Environment(StrEnum):
    """Deployment environment."""

    LOCAL = "local"
    DEV = "dev"
    PROD = "prod"
