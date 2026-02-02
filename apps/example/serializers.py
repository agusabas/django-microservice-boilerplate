"""
Serializers for the Example app.

Separate Read (output) and Write (input) serializers.
Business logic validation belongs in use cases, not here.
"""

from rest_framework import serializers

from apps.example.models import Item


# ============ WRITE SERIALIZERS (Input) ============


class CreateItemSerializer(serializers.Serializer):
    """Input serializer for creating items."""

    title = serializers.CharField(max_length=255)
    description = serializers.CharField(
        max_length=5000, required=False, allow_blank=True, default=""
    )
    price = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False, default="0.00"
    )
    priority = serializers.ChoiceField(
        choices=Item.Priority.choices, required=False, default=Item.Priority.NORMAL
    )


class UpdateItemSerializer(serializers.Serializer):
    """Input serializer for updating items."""

    title = serializers.CharField(max_length=255, required=False)
    description = serializers.CharField(max_length=5000, required=False)
    price = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False
    )
    priority = serializers.ChoiceField(choices=Item.Priority.choices, required=False)
    is_featured = serializers.BooleanField(required=False)


# ============ READ SERIALIZERS (Output) ============


class ItemReadSerializer(serializers.ModelSerializer):
    """Output serializer for item detail."""

    status_display = serializers.CharField(source="get_status_display", read_only=True)
    is_editable = serializers.BooleanField(read_only=True)
    is_publishable = serializers.BooleanField(read_only=True)
    owner_name = serializers.CharField(
        source="owner.username", read_only=True, default=None
    )

    class Meta:
        model = Item
        fields = [
            "id",
            "title",
            "description",
            "status",
            "status_display",
            "priority",
            "price",
            "is_featured",
            "is_editable",
            "is_publishable",
            "owner",
            "owner_name",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class ItemListSerializer(serializers.ModelSerializer):
    """Output serializer for item list (minimal fields)."""

    class Meta:
        model = Item
        fields = [
            "id",
            "title",
            "status",
            "priority",
            "price",
            "is_featured",
            "created_at",
        ]
        read_only_fields = fields
