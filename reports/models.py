from django.db import models

# Create your models here.
# reports/services.py
from django.db.models import Sum, Count, F
from django.utils import timezone
from datetime import timedelta
from inventory2.models import Product, StockMovement
from orders.models import Order

def generate_sales_report(start_date, end_date):
    return Order.objects.filter(
        order_date__range=(start_date, end_date),
        status='DELIVERED'
    ).annotate(
        year=ExtractYear('order_date'),
        month=ExtractMonth('order_date'),
        week=ExtractWeek('order_date'),
    ).values('year', 'month', 'week').annotate(
        total_sales=Sum('total'),
        order_count=Count('id')
    ).order_by('year', 'month', 'week')

def generate_inventory_report():
    return Product.objects.annotate(
        stock_value=F('inventory__quantity') * F('cost_price')
    ).order_by('-stock_value')

def generate_low_stock_report():
    return Product.objects.filter(
        inventory__quantity__lte=F('reorder_level')
    ).select_related('inventory').order_by('inventory__quantity')

def generate_movement_report(days=30):
    end_date = timezone.now()
    start_date = end_date - timedelta(days=days)
    
    return StockMovement.objects.filter(
        created_at__range=(start_date, end_date)
    ).values('product__name', 'movement_type').annotate(
        total_quantity=Sum('quantity')
    ).order_by('product__name', 'movement_type')