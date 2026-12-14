"""Structured error handling with exit-code mapping."""

ERROR_EXIT = {
    "invalid_input": 2,
    "auth_failed": 3,
    "rate_limited": 3,
    "quota_exhausted": 3,
    "captcha": 3,
    "network": 3,
    "no_data": 3,
    "budget_exceeded": 4,
    "spend_confirmation_required": 4,
    "dependency_missing": 5,
    "no_provider": 5,
}


class SeoError(Exception):
    """Structured exception for SEO research operations.

    Attributes:
        code (str): Error classification code (key in ERROR_EXIT or custom).
        message (str): Human-readable error message.
        details (dict): Additional context (e.g., retry_after, fix_command).
        exit_code (int): Process exit code (from ERROR_EXIT or 1 for unknown).
    """

    def __init__(self, code: str, message: str, **details):
        self.code = code
        self.message = message
        self.details = details
        self.exit_code = ERROR_EXIT.get(code, 1)
        super().__init__(message)

    def payload(self) -> dict:
        """Return structured error payload for logging/API responses.

        Returns:
            dict: {"error": code, "message": message, **details}
        """
        return {
            "error": self.code,
            "message": self.message,
            **self.details,
        }
