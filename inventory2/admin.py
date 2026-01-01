from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, Inventory, StockMovement

# ===== Category Admin =====
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'is_active')
    prepopulated_fields = {"slug": ("name",)}
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    ordering = ('name',)

# ===== Product Admin =====
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'sku', 'category', 'unit_price', 'cost_price', 
        'reorder_level', 'is_active', 'created_by', 'image_tag'
    )
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'sku', 'barcode')
    readonly_fields = ('sku', 'created_at', 'updated_at', 'image_tag')
    autocomplete_fields = ('category', 'created_by')
    
    fieldsets = (
        (None, {'fields': ('name', 'description', 'category', 'sku', 'barcode', 'qr_code', 'image')}),
        ('Pricing & Stock', {'fields': ('unit_price', 'cost_price', 'reorder_level', 'is_active')}),
        ('Meta', {'fields': ('created_by', 'created_at', 'updated_at')}),
    )

    def image_tag(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="50" style="object-fit: cover;"/>', obj.image.url)
        return "-"
    image_tag.short_description = 'Image'

# ===== Inventory Admin =====
@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'location', 'needs_restock', 'last_restocked')
    list_filter = ('product__category',)
    search_fields = ('product__name', 'product__sku')
    readonly_fields = ('needs_restock', 'last_restocked')

# ===== StockMovement Admin =====
@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ('product', 'movement_type', 'quantity', 'created_by', 'created_at')
    list_filter = ('movement_type', 'product__category')
    search_fields = ('product__name', 'reference', 'notes')
    autocomplete_fields = ('product', 'created_by')
    readonly_fields = ('created_at',)
