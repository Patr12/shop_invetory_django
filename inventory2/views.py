from django.shortcuts import render
from django.contrib.auth.decorators import login_required
# Create your views here.
from django.db.models import Q 
from django.shortcuts import get_object_or_404
from rest_framework import viewsets, generics, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.contrib import messages
import qrcode
from django.db.models import F, Sum, Count, FloatField
from django.db.models.functions import Cast
from io import BytesIO
from django.core.files import File
from .models import Product
from .models import Product, Category, Inventory, StockMovement
from .serializers import (
    ProductSerializer, 
    CategorySerializer,
    InventorySerializer,
    StockMovementSerializer,
    ProductDetailSerializer
)
from .filters import ProductFilter
from .permissions import IsManagerOrReadOnly
from .services import generate_qr_code

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related('category', 'inventory').all()
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated, IsManagerOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ProductFilter
    search_fields = ['name', 'sku', 'barcode']
    ordering_fields = ['name', 'unit_price', 'inventory__quantity']
    ordering = ['name']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProductDetailSerializer
        return super().get_serializer_class()

    @action(detail=True, methods=['post'])
    def generate_qr(self, request, pk=None):
        product = self.get_object()
        qr_code = generate_qr_code(product)
        product.qr_code = qr_code
        product.save()
        return Response({'status': 'QR code generated'})

    @action(detail=True, methods=['post'])
    def adjust_stock(self, request, pk=None):
        product = self.get_object()
        quantity = request.data.get('quantity', 0)
        movement_type = request.data.get('movement_type', 'ADJ')
        notes = request.data.get('notes', '')

        try:
            quantity = int(quantity)
            if quantity <= 0:
                raise ValueError("Quantity must be positive")
        except (TypeError, ValueError) as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        inventory, created = Inventory.objects.get_or_create(product=product)
        
        if movement_type == 'IN':
            inventory.quantity += quantity
        elif movement_type == 'OUT':
            if inventory.quantity < quantity:
                return Response(
                    {'error': 'Insufficient stock'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            inventory.quantity -= quantity
        else:  # ADJ or other types
            inventory.quantity = quantity
        
        inventory.save()
        
        # Record the movement
        StockMovement.objects.create(
            product=product,
            movement_type=movement_type,
            quantity=quantity,
            notes=notes,
            created_by=request.user
        )
        
        return Response(InventorySerializer(inventory).data)

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    lookup_field = 'slug'

class InventoryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = InventorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ['product__name', 'product__sku']
    
    def get_queryset(self):
        return Inventory.objects.select_related('product').filter(
            product__is_active=True
        ).order_by('product__name')

class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):

    serializer_class = StockMovementSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['product', 'movement_type', 'created_by']
    
    def get_queryset(self):
        return StockMovement.objects.select_related(
            'product', 'created_by'
        ).order_by('-created_at')
    

#========================================================================================
# MWISHO WA API NA MWAZO WA VIES ZA RENDER TEMPLATE
# 
# ==========================================================================  
# # inventory/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from .models import Product, Category, Inventory
from .forms import ProductForm, CategoryForm
from django.db.models import F, Sum, FloatField, ExpressionWrapper
from django.db.models.functions import TruncDay, TruncWeek, TruncMonth, TruncYear

class ProductListView(LoginRequiredMixin, ListView):
    model = Product
    template_name = 'inventory2/product_list.html'
    context_object_name = 'products'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset().select_related('category', 'inventory')
        category_slug = self.request.GET.get('category')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context
    
class ProductListManageView(LoginRequiredMixin, ListView):
    model = Product
    template_name = 'inventory2/manage/product_list.html'
    context_object_name = 'products'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset().select_related('category', 'inventory')
        category_slug = self.request.GET.get('category')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context

class ProductDetailView(LoginRequiredMixin, DetailView):
    model = Product
    template_name = 'inventory2/product_detail.html'
    context_object_name = 'product'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['stock_movements'] = self.object.movements.all()[:10]
        return context

class ProductCreateView(LoginRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'inventory2/product_form.html'
    success_url = reverse_lazy('inventory2:product_list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)

class ProductUpdateView(LoginRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'inventory2/product_form.html'
    success_url = reverse_lazy('inventory:product_list')

# Enhanced category view with search and pagination
def category_products(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category, is_active=True)
    
    # Add search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Add ordering
    order_by = request.GET.get('order_by', 'name')
    if order_by in ['name', 'unit_price', 'created_at']:
        products = products.order_by(order_by)
    
    return render(request, 'inventory2/category_products.html', {
        'category': category,
        'products': products,
        'search_query': search_query,
        'order_by': order_by
    })   

def inventory_report_view(request):
    # Low stock
    low_stock = Product.objects.filter(inventory__quantity__lte=F('reorder_level'))
    
    # Out of stock
    out_of_stock = Product.objects.filter(inventory__quantity=0)
    
    # Stock value per category
     # Stock value per category
    categories_with_value = Category.objects.annotate(
        product_count=Count("products"),
        total_stock=Sum("products__inventory__quantity"),
        total_value=Sum(
            Cast(F("products__inventory__quantity"), FloatField()) *
            Cast(F("products__unit_price"), FloatField())
        )
    )

    return render(request, "inventory2/report.html", {
        "low_stock": low_stock,
        "out_of_stock": out_of_stock,
        "categories_with_value": categories_with_value,
    })


def new_sale(request):
    if request.method == "POST":
        product_id = request.POST.get("product")
        quantity = int(request.POST.get("quantity"))
        product = get_object_or_404(Product, id=product_id)

        # Hakikisha product ina inventory
        inventory, created = Inventory.objects.get_or_create(product=product)

        if inventory.quantity >= quantity:
            # Punguza stock
            inventory.quantity -= quantity
            inventory.save()

            # Record movement (OUT)
            StockMovement.objects.create(
                product=product,
                movement_type="OUT",
                quantity=quantity,
                reference="Walk-in Sale",
                created_by=request.user,
            )

            messages.success(request, f"Mauzo ya {quantity} {product.name} yamefanikiwa!")
        else:
            messages.error(request, f"Stock haitoshi! Zimebaki {inventory.quantity} tu.")

        return redirect("inventory2:new_sale")

    products = Product.objects.all()
    return render(request, "inventory2/new_sale.html", {"products": products})    

def sales_history(request):
    movements = StockMovement.objects.filter(movement_type="OUT").select_related("product", "created_by")
    return render(request, "inventory2/sales_history.html", {"movements": movements})

def sales_report_view(request):
    # Chagua timeframe
    period = request.GET.get("period", "day")  # day/week/month/year

    qs = StockMovement.objects.filter(movement_type="OUT").select_related("product")

    # Hesabu profit per sale
    qs = qs.annotate(
        profit=ExpressionWrapper(
            (F("product__unit_price") - F("product__cost_price")) * F("quantity"),
            output_field=FloatField()
        )
    )

    # Truncate by period
    if period == "day":
        qs = qs.annotate(period=TruncDay("created_at"))
    elif period == "week":
        qs = qs.annotate(period=TruncWeek("created_at"))
    elif period == "month":
        qs = qs.annotate(period=TruncMonth("created_at"))
    elif period == "year":
        qs = qs.annotate(period=TruncYear("created_at"))

    # Group by period
    aggregated = qs.values("period").annotate(
        total_sales=Sum(F("product__unit_price") * F("quantity")),
        total_cost=Sum(F("product__cost_price") * F("quantity")),
        total_profit=Sum("profit"),
        total_quantity=Sum("quantity")
    ).order_by("period")

    # Prepare data list for template
    data_list = []
    for item in aggregated:
        data_list.append({
            "label": item["period"].strftime("%Y-%m-%d") if item["period"] else "N/A",
            "total_sales": item["total_sales"] or 0,
            "total_cost": item["total_cost"] or 0,
            "total_profit": item["total_profit"] or 0,
            "total_quantity": item["total_quantity"] or 0,
        })

    context = {
        "data_list": data_list,
        "period": period,
    }
    return render(request, "inventory2/sales_report.html", context)

def add_stock(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    inventory, created = Inventory.objects.get_or_create(product=product)

    if request.method == "POST":
        quantity = int(request.POST.get("quantity"))
        inventory.quantity += quantity
        inventory.save()

        # Record movement (IN)
        StockMovement.objects.create(
            product=product,
            movement_type="IN",
            quantity=quantity,
            reference="Restock",
            created_by=request.user,
        )

        messages.success(request, f"Stock ya {product.name} imeongezwa kwa {quantity}")
        return redirect("inventory:manage_inventory")

    return render(request, "inventory2/add_stock.html", {"product": product})

@login_required
def create_direct_order(request):
    if request.method == "POST":
        product_id = request.POST.get("product")
        quantity = int(request.POST.get("quantity"))
        product = get_object_or_404(Product, id=product_id)

        inventory, created = Inventory.objects.get_or_create(product=product)

        if inventory.quantity >= quantity:
            inventory.quantity -= quantity
            inventory.save()

            StockMovement.objects.create(
                product=product,
                movement_type="OUT",
                quantity=quantity,
                reference="Walk-in Sale",
                created_by=request.user,
            )

            messages.success(request, f"Mauzo ya {quantity} {product.name} yamefanikiwa!")
        else:
            messages.error(request, f"Stock haitoshi! Zimebaki {inventory.quantity} tu.")

        return redirect("inventory2:create_direct_order")

    products = Product.objects.all()
    return render(request, "inventory2/new_sale.html", {"products": products})


# 2. Angalia/manage inventory
@login_required
def manage_inventory(request):
    inventories = Inventory.objects.select_related("product").all()
    return render(request, "inventory2/manage_inventory.html", {"inventories": inventories})


# 3. Ongeza stock mpya
@login_required
def add_inventory(request):
    if request.method == "POST":
        product_id = request.POST.get("product")
        quantity = int(request.POST.get("quantity"))
        product = get_object_or_404(Product, id=product_id)
        inventory, created = Inventory.objects.get_or_create(product=product)

        inventory.quantity += quantity
        inventory.save()

        StockMovement.objects.create(
            product=product,
            movement_type="IN",
            quantity=quantity,
            reference="Restock",
            created_by=request.user,
        )

        messages.success(request, f"Stock ya {product.name} imeongezwa kwa {quantity}")
        return redirect("inventory2:manage_inventory")

    products = Product.objects.all()
    return render(request, "inventory2/add_inventory.html", {"products": products})

@login_required
def generate_qr(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    # Generate QR code for the product SKU
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(product.sku)
    qr.make(fit=True)
    
    img = qr.make_image(fill='black', back_color='white')
    
    # Save QR code to product.qr_code
    buffer = BytesIO()
    img.save(buffer, 'PNG')
    file_name = f'{product.sku}_qr.png'
    product.qr_code.save(file_name, File(buffer), save=True)
    
    messages.success(request, f'QR code generated for {product.name}!')
    return redirect('inventory2:product_detail', pk=product.pk) 