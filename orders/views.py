# orders/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.db.models import Sum
from .models import Order, OrderItem
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from inventory2.models import Inventory, Product, StockMovement
from .forms import OrderForm, OrderItemFormSet
from django.contrib.admin.views.decorators import staff_member_required

# orders/api/views.py
from rest_framework import viewsets, generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderItemSerializer

class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Order.objects.select_related('customer')
        if not self.request.user.is_staff:
            queryset = queryset.filter(customer=self.request.user)
        return queryset
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        order = self.get_object()
        if order.status not in ['DELIVERED', 'CANCELLED']:
            order.status = 'CANCELLED'
            order.save()
            return Response({'status': 'Order cancelled'})
        return Response(
            {'error': 'Order cannot be cancelled'},
            status=status.HTTP_400_BAD_REQUEST
        )

class OrderItemViewSet(viewsets.ModelViewSet):
    serializer_class = OrderItemSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = OrderItem.objects.select_related('product', 'order')
        if not self.request.user.is_staff:
            queryset = queryset.filter(order__customer=self.request.user)
        return queryset
    
#========================================================================
    #
    #   MWISHO WA API NA MWANZO WA ORDER VIEWS ZA TEMPLATE RENDER
#==================================================================

class OrderListView(LoginRequiredMixin, ListView):
    model = Order
    template_name = 'orders/order_list.html'
    context_object_name = 'orders'
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_staff:
            queryset = queryset.filter(customer=self.request.user)
        return queryset.select_related('customer')

class OrderDetailView(LoginRequiredMixin, DetailView):
    model = Order
    template_name = 'orders/order_detail.html'
    context_object_name = 'order'
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_staff:
            queryset = queryset.filter(customer=self.request.user)
        return queryset.prefetch_related('items__product')

class OrderCreateView(LoginRequiredMixin, CreateView):
    model = Order
    form_class = OrderForm
    template_name = 'orders/order_form.html'
    success_url = reverse_lazy('orders:order_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['formset'] = OrderItemFormSet(self.request.POST)
        else:
            context['formset'] = OrderItemFormSet()
        context['products'] = Product.objects.filter(is_active=True)
        return context
    
    def form_valid(self, form):
        form.instance.customer = self.request.user
        context = self.get_context_data()
        formset = context['formset']

        # 🔹 Validate stock before saving
        for item_form in formset:
            if item_form.cleaned_data:
                product = item_form.cleaned_data['product']
                quantity = item_form.cleaned_data['quantity']
                
                inventory = Inventory.objects.filter(product=product).first()
                
                if not inventory or inventory.quantity < quantity:
                    messages.error(
                        self.request,
                        f"Stock ya {product.name} haitoshi! Zimebaki {inventory.quantity if inventory else 0} tu."
                    )
                    return self.render_to_response(self.get_context_data(form=form))

        # Ikiwa stock ipo
        if formset.is_valid():
            self.object = form.save()
            formset.instance = self.object
            formset.save()

            # Punguza stock baada ya order ku-save
            for item_form in formset:
                if item_form.cleaned_data:
                    product = item_form.cleaned_data['product']
                    quantity = item_form.cleaned_data['quantity']
                    inventory = Inventory.objects.get(product=product)
                    inventory.quantity -= quantity
                    inventory.save()
                    
                    # Record stock movement (OUT)
                    StockMovement.objects.create(
                        product=product,
                        movement_type="OUT",
                        quantity=quantity,
                        reference=f"Order #{self.object.id}",
                        created_by=self.request.user
                    )

            return redirect(self.get_success_url())
        else:
            return self.render_to_response(self.get_context_data(form=form))
        
def order_invoice_view(request, pk):
    order = get_object_or_404(Order, pk=pk)
    return render(request, "orders/order_invoice.html", {"order": order})

@login_required
def cart_view(request):
    # Pata order ya Pending kwa user huyu
    cart = Order.objects.filter(customer=request.user, status='Pending').first()
    
    cart_items = cart.items.all() if cart else []

    context = {
        'cart': cart,
        'cart_items': cart_items,
    }
    return render(request, 'core/cart.html', context)

@login_required
def checkout_view(request):
    # Pata cart ya current user
    cart = Order.objects.filter(customer=request.user, status='Pending').first()
    if not cart or cart.items.count() == 0:
        messages.info(request, "Your cart is empty.")
        return redirect('core:cart')
    
    if request.method == 'POST':
        # Update shipping info
        cart.shipping_address = request.POST.get('shipping_address', '')
        cart.notes = request.POST.get('notes', '')
        cart.save()

        # Badilisha status kuwa Processing
        cart.status = 'Processing'
        cart.save()
        
        messages.success(request, "Your order has been placed successfully!")
        return redirect('core:cart')
    
    # Prepare context for template
    cart_items = cart.items.all()  # assuming related_name='items' in OrderItem
    cart_total = sum([item.quantity * item.unit_price for item in cart_items])
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'cart_total': cart_total,
        'user': request.user,
    }
    
    return render(request, 'orders/checkout.html', context)

@login_required
def my_orders_view(request):
    # Pata orders zote za user aliyesajiliwa, ukizipanga kutoka mpya hadi ya zamani
    orders = Order.objects.filter(customer=request.user).order_by('-order_date')
    
    context = {
        'orders': orders
    }
    
    return render(request, 'orders/my_orders.html', context)

@login_required
def order_detail_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})

#=============================================================
# HAPA NI KWA SHOPKEEPR 
#==========================================================
@staff_member_required
def manage_orders_view(request):
    """Shopkeeper anaona orders zote ambazo bado hazijakamilika"""
    orders = Order.objects.select_related("customer").prefetch_related("items__product").exclude(status="DELIVERED")
    return render(request, "orders/shopkeeper/manage_order.html", {"orders": orders})

@staff_member_required
def delivered_orders_history(request):
    """Shopkeeper anaona history ya mauzo (orders zilizodeliveriwa)"""
    delivered_orders = (
        Order.objects.select_related("customer")
        .prefetch_related("items__product")
        .filter(status="DELIVERED")
    )
    return render(request, "orders/shopkeeper/delivered_history.html", {"orders": delivered_orders})

@staff_member_required
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status in dict(Order.ORDER_STATUS).keys():
            order.status = new_status
            order.save()
            messages.success(request, f"Order #{order.id} imebadilishwa kuwa {order.status}")
        else:
            messages.error(request, "Status si sahihi.")
        return redirect("orders:manage_orders")
    return render(request, "orders/shopkeeper/update_order_status.html", {"order": order})


