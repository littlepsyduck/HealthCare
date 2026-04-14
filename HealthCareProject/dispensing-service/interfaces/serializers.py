from rest_framework import serializers

class OrderItemSerializer(serializers.Serializer):
    product_id = serializers.CharField()
    name = serializers.CharField()
    quantity = serializers.IntegerField()
    unit_price = serializers.FloatField(source='unit_price.amount')
    cost = serializers.FloatField(source='cost.amount')

class OrderResponseSerializer(serializers.Serializer):
    id = serializers.CharField()
    user_id = serializers.CharField()
    status = serializers.CharField(source='status.value')
    total_amount = serializers.FloatField(source='total_amount.amount')
    items = OrderItemSerializer(many=True)

class PaymentConfirmSerializer(serializers.Serializer):
    transaction_id = serializers.CharField(required=False)
