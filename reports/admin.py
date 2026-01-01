# reports/admin.py
from django.contrib import admin
from django.db import models
from inventory2.models import Product, StockMovement
from orders.models import Order

# ===== Proxy Models =====
class SalesReport(Order):
    class Meta:
        proxy = True
        verbose_name = "Sales Report"
        verbose_name_plural = "Sales Reports"

class InventoryReport(Product):
    class Meta:
        proxy = True
        verbose_name = "Inventory Report"
        verbose_name_plural = "Inventory Reports"

class LowStockReport(Product):
    class Meta:
        proxy = True
        verbose_name = "Low Stock Report"
        verbose_name_plural = "Low Stock Reports"

class StockMovementReport(StockMovement):
    class Meta:
        proxy = True
        verbose_name = "Stock Movement Report"
        verbose_name_plural = "Stock Movement Reports"

# ===== Admin Classes =====
@admin.register(SalesReport)
class SalesReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'order_date', 'status', 'total')
    list_filter = ('status', 'order_date')
    search_fields = ('customer__username', 'customer__email')
    readonly_fields = ('id', 'customer', 'order_date', 'status', 'total')

@admin.register(InventoryReport)
class InventoryReportAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'unit_price', 'cost_price', 'inventory_quantity', 'stock_value')
    search_fields = ('name', 'category__name')
    readonly_fields = ('name', 'category', 'unit_price', 'cost_price', 'inventory_quantity', 'stock_value')

    def inventory_quantity(self, obj):
        return obj.inventory.quantity if hasattr(obj, 'inventory') else 0
    inventory_quantity.short_description = 'Quantity'

    def stock_value(self, obj):
        return obj.unit_price * self.inventory_quantity(obj)
    stock_value.short_description = 'Stock Value'

@admin.register(LowStockReport)
class LowStockReportAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'inventory_quantity', 'reorder_level')
    search_fields = ('name', 'category__name')
    readonly_fields = ('name', 'category', 'inventory_quantity', 'reorder_level')

    def inventory_quantity(self, obj):
        return obj.inventory.quantity if hasattr(obj, 'inventory') else 0
    inventory_quantity.short_description = 'Quantity'

@admin.register(StockMovementReport)
class StockMovementReportAdmin(admin.ModelAdmin):
    list_display = ('product', 'movement_type', 'quantity', 'created_by', 'created_at')
    list_filter = ('movement_type', 'created_at')
    search_fields = ('product__name', 'created_by__username')
    readonly_fields = ('product', 'movement_type', 'quantity', 'created_by', 'created_at')
