from rest_framework import serializers

class InitProfileSerializer(serializers.Serializer):
    user_id = serializers.CharField(max_length=36)
    fullname = serializers.CharField(max_length=200)

class InsuranceAddSerializer(serializers.Serializer):
    card_number = serializers.CharField(max_length=50)
    provider = serializers.CharField(max_length=100)
    expire_date = serializers.CharField()

class AddressAddSerializer(serializers.Serializer):
    street = serializers.CharField(max_length=200)
    city = serializers.CharField(max_length=100)
    zip_code = serializers.CharField(max_length=20)
    is_primary = serializers.BooleanField(default=False)

class PatientResponseSerializer(serializers.Serializer):
    id = serializers.CharField()
    user_id = serializers.CharField()
    fullname = serializers.CharField()
    total_spent = serializers.FloatField()
    
    # Nested info
    insurance_card = serializers.DictField(allow_null=True, read_only=True)
    addresses = serializers.SerializerMethodField()
    
    def get_addresses(self, obj):
        return [
            {"value": info.value, "is_primary": info.is_primary}
            for info in obj._info_list if info.info_type == "address"
        ]
        
    def to_representation(self, instance):
        ret = super().to_representation(instance)
        if instance.insurance_card:
            ret['insurance_card'] = {
                'card_number': instance.insurance_card.card_number,
                'provider': instance.insurance_card.provider,
                'expire_date': instance.insurance_card.expire_date
            }
        return ret
