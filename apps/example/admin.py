"""Admin configuration for the Example app."""

from django.contrib import admin

from apps.example.models import Item


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = [
        "short_id",
        "title",
        "status",
        "priority",
        "price",
        "is_featured",
        "owner",
        "created_at",
    ]
    list_filter = ["status", "priority", "is_featured", "created_at"]
    search_fields = ["title", "description", "id"]
    ordering = ["-created_at"]
    readonly_fields = ["id", "created_at", "updated_at"]
    list_select_related = ["owner"]
    date_hierarchy = "created_at"

    fieldsets = [
        (
            "Item Info",
            {
                "fields": ["id", "title", "description", "status", "priority"],
            },
        ),
        (
            "Pricing & Features",
            {
                "fields": ["price", "is_featured"],
            },
        ),
        (
            "Ownership",
            {
                "fields": ["owner"],
            },
        ),
        (
            "Timestamps",
            {
                "fields": ["created_at", "updated_at"],
                "classes": ["collapse"],
            },
        ),
    ]

    actions = ["mark_as_active", "mark_as_archived"]

    @admin.display(description="ID")
    def short_id(self, obj):
        return str(obj.id)[:8]

    @admin.action(description="Mark selected items as active")
    def mark_as_active(self, request, queryset):
        updated = queryset.filter(status=Item.Status.DRAFT).update(
            status=Item.Status.ACTIVE
        )
        self.message_user(request, f"{updated} items marked as active.")

    @admin.action(description="Mark selected items as archived")
    def mark_as_archived(self, request, queryset):
        updated = queryset.exclude(status=Item.Status.ARCHIVED).update(
            status=Item.Status.ARCHIVED
        )
        self.message_user(request, f"{updated} items archived.")
