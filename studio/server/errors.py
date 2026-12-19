class StudioError(Exception):
    """An error with a plain sentence and an HTTP status. `need` names what the caller must supply (for example "key")."""

    def __init__(self, message: str, status: int = 400, need: str | None = None):
        super().__init__(message)
        self.message = message
        self.status = status
        self.need = need
