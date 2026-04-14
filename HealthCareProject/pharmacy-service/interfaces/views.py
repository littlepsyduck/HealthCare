from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from infrastructure.repositories import DjangoProductRepository
from application.services import PharmacyApplicationService, DomainException
from interfaces.serializers import (
    ProductCreateSerializer, ProductResponseSerializer,
    BatchReceiveSerializer, BlockInventorySerializer
)


def get_service():
    repo = DjangoProductRepository()
    return PharmacyApplicationService(product_repo=repo)


class ProductListCreateAPIView(APIView):
    def get(self, request):
        repo = DjangoProductRepository()
        category_id = request.query_params.get('category_id')
        products = repo.get_all(category_id=category_id)
        serializer = ProductResponseSerializer(products, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ProductCreateSerializer(data=request.data)
        if serializer.is_valid():
            svc = get_service()
            try:
                product = svc.create_product(
                    name=serializer.validated_data['name'],
                    sku=serializer.validated_data['sku'],
                    price=serializer.validated_data['price'],
                    category_id=serializer.validated_data.get('category_id'),
                    is_rx=serializer.validated_data.get('is_prescription_required', False)
                )
                res = ProductResponseSerializer(product)
                return Response(res.data, status=status.HTTP_201_CREATED)
            except DomainException as e:
                return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class InventoryReceiveAPIView(APIView):
    def post(self, request, product_id):
        serializer = BatchReceiveSerializer(data=request.data)
        if serializer.is_valid():
            svc = get_service()
            # Django sets date as text from serializer if handled manually, let's grab original
            date_str = request.data.get('expiration_date')
            try:
                product = svc.receive_stock(
                    product_id=product_id,
                    batch_number=serializer.validated_data['batch_number'],
                    expiration_date_str=date_str,
                    quantity=serializer.validated_data['quantity']
                )
                res = ProductResponseSerializer(product)
                return Response(res.data)
            except DomainException as e:
                return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class InventoryBlockAPIView(APIView):
    def post(self, request):
        serializer = BlockInventorySerializer(data=request.data)
        if serializer.is_valid():
            svc = get_service()
            try:
                success = svc.block_inventory(
                    product_id=serializer.validated_data['product_id'],
                    quantity=serializer.validated_data['quantity']
                )
                return Response({"success": success})
            except DomainException as e:
                return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
