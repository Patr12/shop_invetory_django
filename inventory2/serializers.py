# inventory/serializers.py
from rest_framework import serializers
from .models import Product, Category, Inventory, StockMovement
from accounts.serializers import UserSerializer

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'slug', 'parent']

class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        write_only=True
    )
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'description', 'category', 'category_id',
            'sku', 'barcode', 'unit_price', 'cost_price',
            'reorder_level', 'is_active', 'created_at'
        ]

class ProductDetailSerializer(ProductSerializer):
    inventory = serializers.SerializerMethodField()
    movements = serializers.SerializerMethodField()
    
    class Meta(ProductSerializer.Meta):
        fields = ProductSerializer.Meta.fields + [
            'inventory', 'movements', 'qr_code'
        ]
    
    def get_inventory(self, obj):
        inventory = getattr(obj, 'inventory', None)
        if inventory:
            return InventorySerializer(inventory).data
        return None
    
    def get_movements(self, obj):
        movements = obj.movements.all()[:10]  # Last 10 movements
        return StockMovementSerializer(movements, many=True).data

class InventorySerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    status = serializers.SerializerMethodField()
    
    class Meta:
        model = Inventory
        fields = ['id', 'product', 'quantity', 'last_restocked', 'location', 'status']
    
    def get_status(self, obj):
        if obj.quantity == 0:
            return 'out_of_stock'
        elif obj.needs_restock:
            return 'low_stock'
        return 'in_stock'

class StockMovementSerializer(serializers.ModelSerializer):
    product = serializers.StringRelatedField()
    created_by = UserSerializer(read_only=True)
    movement_type_display = serializers.CharField(source='get_movement_type_display')
    
    class Meta:
        model = StockMovement
        fields = [
            'id', 'product', 'movement_type', 'movement_type_display',
            'quantity', 'reference', 'notes', 'created_by', 'created_at'
        ]