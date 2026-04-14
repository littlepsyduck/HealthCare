from django.contrib import admin
from django.urls import path
from interfaces.views import ProductListCreateAPIView, InventoryReceiveAPIView, InventoryBlockAPIView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/products', ProductListCreateAPIView.as_view(), name='product-list-create'),
    path('api/products/<str:product_id>/inventory/receive', InventoryReceiveAPIView.as_view(), name='inventory-receive'),
    path('api/inventory/block', InventoryBlockAPIView.as_view(), name='inventory-block'),
]
