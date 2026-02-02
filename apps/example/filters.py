"""Filters for the Example app."""

import django_filters

from apps.example.models import Item


class ItemFilter(django_filters.FilterSet):
    """Filter for Item list endpoint."""

    status = django_filters.ChoiceFilter(choices=Item.Status.choices)
    priority = django_filters.ChoiceFilter(choices=Item.Priority.choices)
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
    is_featured = django_filters.BooleanFilter()
    created_after = django_filters.DateTimeFilter(
        field_name="created_at", lookup_expr="gte"
    )
    created_before = django_filters.DateTimeFilter(
        field_name="created_at", lookup_expr="lte"
    )
    search = django_filters.CharFilter(method="filter_search")

    class Meta:
        model = Item
        fields = ["status", "priority", "is_featured", "owner"]

    def filter_search(self, queryset, name, value):
        """Search by title or description."""
        from django.db.models import Q

        return queryset.filter(
            Q(title__icontains=value) | Q(description__icontains=value)
        )
