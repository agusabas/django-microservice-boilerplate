"""Base use case classes for Clean Architecture."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class BaseOutput:
    """Base output for all use cases."""

    success: bool
    error: str | None = None
    error_code: str | None = None


class UseCase(Protocol):
    """Protocol for use cases."""

    def execute(self, input_dto) -> BaseOutput: ...
