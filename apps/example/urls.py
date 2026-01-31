from django.urls import path

from apps.example import views

app_name = "example"

urlpatterns = [
    path("items/", views.ItemListCreateView.as_view(), name="item-list-create"),
    path("items/<uuid:pk>/", views.ItemDetailView.as_view(), name="item-detail"),
]
