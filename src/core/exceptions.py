"""Application-wide exception classes."""

from fastapi import HTTPException, status


class ExternalAPIError(HTTPException):
    """Failure communicating with an external API."""

    def __init__(self, detail: str = "External API error") -> None:
        super().__init__(status_code=status.HTTP_502_BAD_GATEWAY, detail=detail)


class LLMServiceError(HTTPException):
    """LLM provider is unavailable or returned an unusable response."""

    def __init__(self, detail: str = "LLM responses are not currently available") -> None:
        super().__init__(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail)
