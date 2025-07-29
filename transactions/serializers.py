from rest_framework import serializers
from .models import CashFlow

class CashFlowSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    class Meta:
        model = CashFlow
        fields = '__all__'
        read_only_fields = ('user',) 