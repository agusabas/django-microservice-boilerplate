"""Factory Boy factories for Example app tests."""

import factory
from factory.django import DjangoModelFactory

from apps.example.models import Item


class ItemFactory(DjangoModelFactory):
    """Factory for Item model."""

    class Meta:
        model = Item

    title = factory.Sequence(lambda n: f"Item {n}")
    description = factory.Faker("paragraph")
    status = Item.Status.DRAFT
    priority = Item.Priority.NORMAL
    price = factory.Faker("pydecimal", left_digits=3, right_digits=2, positive=True)
    is_featured = False

    class Params:
        active = factory.Trait(status=Item.Status.ACTIVE)
        archived = factory.Trait(status=Item.Status.ARCHIVED)
        featured = factory.Trait(is_featured=True)
        high_priority = factory.Trait(priority=Item.Priority.HIGH)
        publishable = factory.Trait(
            description=factory.Faker("paragraph"),
            price=factory.Faker(
                "pydecimal", left_digits=3, right_digits=2, positive=True, min_value=1
            ),
        )
