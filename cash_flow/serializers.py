from rest_framework import serializers
from .models import Status, TransactionType, Category, Subcategory, CashFlow


class StatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Status
        fields = ['id', 'name', 'created_at']


class TransactionTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransactionType
        fields = ['id', 'name', 'created_at']


class SubcategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Subcategory
        fields = ['id', 'name', 'created_at']


class CategorySerializer(serializers.ModelSerializer):
    subcategories = SubcategorySerializer(many=True, read_only=True)
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'subcategories', 'created_at']


class CashFlowSerializer(serializers.ModelSerializer):
    status_name = serializers.CharField(source='status.name', read_only=True)
    transaction_type_name = serializers.CharField(source='transaction_type.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    subcategory_name = serializers.CharField(source='subcategory.name', read_only=True)
    
    class Meta:
        model = CashFlow
        fields = [
            'id', 'date', 'status', 'status_name', 'transaction_type', 
            'transaction_type_name', 'category', 'category_name', 
            'subcategory', 'subcategory_name', 'amount', 'comment', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def validate(self, data):
        category = data.get('category')
        subcategory = data.get('subcategory')
        
        if category and subcategory and hasattr(subcategory, 'category') and subcategory.category != category:
            raise serializers.ValidationError(
                "Подкатегория должна соответствовать выбранной категории"
            )
        
        return data


class CashFlowCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CashFlow
        fields = [
            'date', 'status', 'transaction_type', 'category', 
            'subcategory', 'amount', 'comment'
        ]
    
    def validate(self, data):
        category = data.get('category')
        subcategory = data.get('subcategory')
        
        if category and subcategory and hasattr(subcategory, 'category') and subcategory.category != category:
            raise serializers.ValidationError(
                "Подкатегория должна соответствовать выбранной категории"
            )
        
        return data
