from rest_framework import serializers

class ProductCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200)
    sku = serializers.CharField(max_length=50)
    price = serializers.FloatField()
    category_id = serializers.CharField(max_length=36, required=False, allow_null=True)
    is_prescription_required = serializers.BooleanField(default=False)

class ProductResponseSerializer(serializers.Serializer):
    id = serializers.CharField()
    name = serializers.CharField()
    sku = serializers.CharField(source='sku.value')
    price = serializers.FloatField(source='price.amount')
    category_id = serializers.CharField()
    is_prescription_required = serializers.BooleanField()
    total_quantity = serializers.IntegerField()

class BatchReceiveSerializer(serializers.Serializer):
    batch_number = serializers.CharField(max_length=50)
    expiration_date = serializers.DateField(format="%Y-%m-%d")
    quantity = serializers.IntegerField()

class BlockInventorySerializer(serializers.Serializer):
    product_id = serializers.CharField()
    quantity = serializers.IntegerField()
