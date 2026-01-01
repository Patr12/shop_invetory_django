from django.shortcuts import render

# Create your views here.
# reports/views.py
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from orders.models import Order
from inventory2.models import Product
# reports/api/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum, Count
from orders.models import Order
from inventory2.models import Product

class SalesReportAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        time_period = request.query_params.get('period', '7')  # Default to 7 days
        end_date = timezone.now()
        start_date = end_date - timedelta(days=int(time_period))
        
        data = Order.objects.filter(
            order_date__range=(start_date, end_date),
            status='DELIVERED'
        ).aggregate(
            total_sales=Sum('total'),
            order_count=Count('id')
        )
        
        return Response(data)

class InventoryReportAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        low_stock = Product.objects.filter(
            inventory__quantity__lte=F('reorder_level')
        ).count()
        
        out_of_stock = Product.objects.filter(
            inventory__quantity=0
        ).count()
        
        return Response({
            'low_stock': low_stock,
            'out_of_stock': out_of_stock
        })
#==========================================================

#   MWISHO WA API ZA ROUTER KWENYE MOBILE APP 
#
#===========================================================

@login_required
def sales_report_view(request):
    time_period = request.GET.get('period', '7')  # Default to 7 days
    end_date = timezone.now()
    start_date = end_date - timedelta(days=int(time_period))
    
    orders = Order.objects.filter(
        order_date__range=(start_date, end_date),
        status='DELIVERED'
    )
    
    total_sales = orders.aggregate(total=Sum('total'))['total'] or 0
    order_count = orders.count()
    
    return render(request, 'reports/sales.html', {
        'orders': orders,
        'total_sales': total_sales,
        'order_count': order_count,
        'start_date': start_date,
        'end_date': end_date,
        'period_options': [7, 30, 90, 365]
    })

@login_required
def inventory_report_view(request):
    low_stock = Product.objects.filter(inventory__quantity__lte=F('reorder_level'))
    out_of_stock = Product.objects.filter(inventory__quantity=0)
    
    return render(request, 'reports/inventory.html', {
        'low_stock': low_stock,
        'out_of_stock': out_of_stock
    })