from rest_framework import serializers
from .models import PaymentRecord

import logging
logger = logging.getLogger('payments')

logger.warning("Card encrypted before saving")

class PaymentRecordSerializer(serializers.ModelSerializer):
    # Accept card number as input but never return it in responses
    card_number = serializers.CharField(write_only=True)

    class Meta:
        model = PaymentRecord
        fields = ['id', 'owner', 'card_number', 'amount', 'created_at']
        read_only_fields = ['id', 'owner', 'created_at']

    def create(self, validated_data):
        card_number = validated_data.pop('card_number')
        record = PaymentRecord(**validated_data)
        record.owner = self.context['request'].user
        record.set_card_number(card_number)
        record.save()
        return record