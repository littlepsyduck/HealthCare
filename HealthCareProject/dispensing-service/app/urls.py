from django.urls import path
from interfaces.views import OrderListView, OrderDetailView, StartPaymentView, ConfirmPaymentView, ConfirmDeliveryView

urlpatterns = [
    path('api/orders', OrderListView.as_view(), name='order-list'),
    path('api/orders/<str:order_id>', OrderDetailView.as_view(), name='order-detail'),
    path('api/orders/<str:order_id>/pay/start', StartPaymentView.as_view(), name='order-pay-start'),
    path('api/orders/<str:order_id>/pay/confirm', ConfirmPaymentView.as_view(), name='order-pay-confirm'),
    path('api/orders/<str:order_id>/deliver', ConfirmDeliveryView.as_view(), name='order-deliver'),
]
