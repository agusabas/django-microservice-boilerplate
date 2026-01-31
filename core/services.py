"""Base service classes for Clean Architecture."""

from typing import Generic, TypeVar

from django.db.models import Model, QuerySet

T = TypeVar("T", bound=Model)


class BaseQueryService(Generic[T]):
    """
    Base class for read-only service operations.

    Subclasses must set `model` class attribute.

    Example:
        class ItemService(BaseQueryService['Item']):
            model = Item
    """

    model: type[T]

    @classmethod
    def get_by_id(cls, pk) -> T | None:
        """Retrieve a single instance by primary key."""
        return cls.model.objects.filter(pk=pk).first()

    @classmethod
    def get_all(cls) -> QuerySet[T]:
        """Retrieve all instances."""
        return cls.model.objects.all()

    @classmethod
    def exists(cls, pk) -> bool:
        """Check if an instance exists."""
        return cls.model.objects.filter(pk=pk).exists()
