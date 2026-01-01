# reports/urls.py
from django.urls import path
from . import views
from .views import SalesReportAPIView, InventoryReportAPIView

app_name = 'reports'  # 👈 Hii ndio ilikosekana

urlpatterns = [
    # Template Views
    path('sales/', views.sales_report_view, name='sales-report'),
    path('inventory/', views.inventory_report_view, name='inventory-report'),
    
    # API Views
    path('api/sales/', SalesReportAPIView.as_view(), name='api-sales-report'),
    path('api/inventory/', InventoryReportAPIView.as_view(), name='api-inventory-report'),
]
