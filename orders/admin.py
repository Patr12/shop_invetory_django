from django.contrib import admin
from .models import Order, OrderItem

# ===== Inline OrderItem =====
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('subtotal',)
    autocomplete_fields = ('product',)
    can_delete = True

# ===== Order Admin =====
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'order_date', 'status', 'total', 'shipping_address')
    list_filter = ('status', 'order_date', 'customer')
    search_fields = ('customer__username', 'customer__email', 'shipping_address', 'notes')
    readonly_fields = ('total', 'order_date')
    inlines = [OrderItemInline]
    autocomplete_fields = ('customer',)

    actions = ['mark_as_processing', 'mark_as_shipped', 'mark_as_delivered', 'mark_as_cancelled']

    # ===== Custom Actions =====
    def mark_as_processing(self, request, queryset):
        updated = queryset.update(status='PROCESSING')
        self.message_user(request, f"{updated} order(s) marked as Processing.")
    mark_as_processing.short_description = "Mark selected orders as Processing"

    def mark_as_shipped(self, request, queryset):
        updated = queryset.update(status='SHIPPED')
        self.message_user(request, f"{updated} order(s) marked as Shipped.")
    mark_as_shipped.short_description = "Mark selected orders as Shipped"

    def mark_as_delivered(self, request, queryset):
        updated = queryset.update(status='DELIVERED')
        self.message_user(request, f"{updated} order(s) marked as Delivered.")
    mark_as_delivered.short_description = "Mark selected orders as Delivered"

    def mark_as_cancelled(self, request, queryset):
        updated = queryset.update(status='CANCELLED')
        self.message_user(request, f"{updated} order(s) marked as Cancelled.")
    mark_as_cancelled.short_description = "Mark selected orders as Cancelled"

# ===== OrderItem Admin =====
@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity', 'unit_price', 'subtotal')
    search_fields = ('product__name', 'order__customer__username', 'order__id')
    readonly_fields = ('subtotal',)
    autocomplete_fields = ('order', 'product')
