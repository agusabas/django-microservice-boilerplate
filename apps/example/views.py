"""
Views for the Example app.

Views are thin — they handle HTTP concerns only:
1. Parse and validate request (serializer)
2. Build DTO and execute use case
3. Format and return response
"""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.example.filters import ItemFilter
from apps.example.models import Item
from apps.example.serializers import (
    CreateItemSerializer,
    ItemListSerializer,
    ItemReadSerializer,
    UpdateItemSerializer,
)
from apps.example.services import ItemService
from apps.example.use_cases import (
    CreateItemInput,
    CreateItemUseCase,
    GetItemInput,
    GetItemUseCase,
    UpdateItemInput,
    UpdateItemUseCase,
)
from core.pagination import StandardPagination


class ItemListCreateView(APIView):
    """
    List items or create a new item.

    GET  /api/example/items/
    POST /api/example/items/
    """

    permission_classes = [AllowAny]

    def get(self, request: Request) -> Response:
        """List active items with filtering, search, and pagination."""
        queryset = (
            Item.objects.filter(status=Item.Status.ACTIVE)
            .select_related("owner")
            .order_by("-created_at")
        )

        # Apply filtering
        filterset = ItemFilter(request.query_params, queryset=queryset)
        if filterset.is_valid():
            queryset = filterset.qs

        # Apply pagination
        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)

        if page is not None:
            serializer = ItemListSerializer(page, many=True)
            return paginator.get_paginated_response(serializer.data)

        serializer = ItemListSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request: Request) -> Response:
        """Create a new item."""
        serializer = CreateItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        use_case = CreateItemUseCase()
        input_dto = CreateItemInput(
            title=serializer.validated_data["title"],
            description=serializer.validated_data.get("description", ""),
            price=serializer.validated_data.get("price", "0.00"),
            priority=serializer.validated_data.get("priority", 2),
            owner_id=(
                request.user.id if request.user.is_authenticated else None
            ),
        )

        output = use_case.execute(input_dto)

        if not output.success:
            return Response(
                {"error": output.error, "code": output.error_code},
                status=status.HTTP_400_BAD_REQUEST,
            )

        item = ItemService.get_by_id(output.item_id)
        return Response(
            ItemReadSerializer(item).data,
            status=status.HTTP_201_CREATED,
        )


class ItemDetailView(APIView):
    """
    Retrieve or update a single item.

    GET   /api/example/items/<uuid:pk>/
    PATCH /api/example/items/<uuid:pk>/
    """

    permission_classes = [AllowAny]

    def get(self, request: Request, pk) -> Response:
        """Get item details."""
        use_case = GetItemUseCase()
        output = use_case.execute(GetItemInput(item_id=pk))

        if not output.success:
            return Response(
                {"error": output.error},
                status=status.HTTP_404_NOT_FOUND,
            )

        item = ItemService.get_by_id(pk)
        return Response(ItemReadSerializer(item).data)

    def patch(self, request: Request, pk) -> Response:
        """Update an item."""
        serializer = UpdateItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        use_case = UpdateItemUseCase()
        output = use_case.execute(
            UpdateItemInput(item_id=pk, **serializer.validated_data)
        )

        if not output.success:
            status_code = (
                status.HTTP_404_NOT_FOUND
                if output.error_code == "NOT_FOUND"
                else status.HTTP_400_BAD_REQUEST
            )
            return Response({"error": output.error}, status=status_code)

        item = ItemService.get_by_id(pk)
        return Response(ItemReadSerializer(item).data)
