from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from infrastructure.repositories import DjangoOrderRepository
from application.services import OrderApplicationService, DomainException
from interfaces.serializers import OrderResponseSerializer, PaymentConfirmSerializer

def get_service():
    repo = DjangoOrderRepository()
    return OrderApplicationService(order_repo=repo)


class OrderListView(APIView):
    def get(self, request):
        user_id = request.query_params.get('user_id')
        repo = DjangoOrderRepository()
        if user_id:
            orders = repo.get_by_user_id(user_id)
        else:
            orders = repo.get_all()
            
        serializer = OrderResponseSerializer(orders, many=True)
        return Response(serializer.data)

    def post(self, request):
        """Mock endpoint to manually trigger CartSubmitted logic without event bus"""
        user_id = request.data.get('user_id')
        items = request.data.get('items', [])
        svc = get_service()
        try:
            order = svc.handle_cart_submitted(user_id, items)
            return Response(OrderResponseSerializer(order).data, status=status.HTTP_201_CREATED)
        except DomainException as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class OrderDetailView(APIView):
    def get(self, request, order_id):
        repo = DjangoOrderRepository()
        order = repo.get_by_id(order_id)
        if not order:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(OrderResponseSerializer(order).data)


class StartPaymentView(APIView):
    def post(self, request, order_id):
        svc = get_service()
        try:
            order = svc.lock_order_for_payment(order_id)
            return Response(OrderResponseSerializer(order).data)
        except DomainException as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ConfirmPaymentView(APIView):
    def post(self, request, order_id):
        serializer = PaymentConfirmSerializer(data=request.data)
        if serializer.is_valid():
            svc = get_service()
            try:
                order = svc.confirm_payment(order_id)
                return Response(OrderResponseSerializer(order).data)
            except DomainException as e:
                return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_400_BAD_REQUEST)


class ConfirmDeliveryView(APIView):
    def post(self, request, order_id):
        svc = get_service()
        try:
            order = svc.fulfill_order(order_id)
            return Response(OrderResponseSerializer(order).data)
        except DomainException as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
