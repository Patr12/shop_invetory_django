# core/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView, ListView, DetailView
from django.contrib import messages
from django.urls import reverse
from django.conf import settings
from inventory2.models import Product, Category
from orders.models import Order, OrderItem
from .models import HomePageSettings, ContactMessage, Service
from .forms import ContactForm
from django.contrib.auth.decorators import login_required


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get homepage settings
        homepage_settings = HomePageSettings.objects.first()
        
        # Featured products
        if homepage_settings and homepage_settings.featured_products.exists():
            featured_products = homepage_settings.featured_products.all()[:8]
        else:
            featured_products = Product.objects.filter(is_active=True).order_by('?')[:8]
        
        # Latest products
        latest_products = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
        # Categories
        categories = Category.objects.filter(is_active=True).order_by('name')[:6]
        
        context.update({
            'featured_products': featured_products,
            'latest_products': latest_products,
            'services': Service.objects.filter(is_active=True),
            'categories': categories,
        })
        return context

class AboutView(TemplateView):
    template_name = "core/about.html"

class ServicesView(ListView):
    model = Service
    template_name = "core/services.html"
    context_object_name = "services"
    
    def get_queryset(self):
        return Service.objects.filter(is_active=True).order_by('order')

class ContactView(TemplateView):
    template_name = "core/contact.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = ContactForm()
        return context
    
    def post(self, request, *args, **kwargs):
        form = ContactForm(request.POST)
        if form.is_valid():
            message = ContactMessage.objects.create(
                name=form.cleaned_data['name'],
                email=form.cleaned_data['email'],
                subject=form.cleaned_data['subject'],
                message=form.cleaned_data['message']
            )
            messages.success(request, "Your message has been sent successfully!")
            return redirect('core:contact')
        
        context = self.get_context_data()
        context['form'] = form
        return render(request, self.template_name, context)

class ProductDetailView(DetailView):
    model = Product
    template_name = "core/product_detail.html"
    context_object_name = "product"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.get_object()
        
        # Related products (same category)
        related_products = Product.objects.filter(
            category=product.category,
            is_active=True
        ).exclude(id=product.id)[:4]
        
        context['related_products'] = related_products
        return context

def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    
    if not request.user.is_authenticated:
        messages.info(request, "Please login or register to add items to your cart")
        return redirect(f"{settings.LOGIN_URL}?next={reverse('core:product_detail', args=[product.id])}")
    
    # Get or create cart for the user
    cart, created = Order.objects.get_or_create(customer=request.user, status='Pending')
    
    # Add item to cart
    cart_item, created = OrderItem.objects.get_or_create(
        order=cart,
        product=product,
        defaults={'quantity': 1,  'unit_price': product.unit_price }
    )
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    
    messages.success(request, f"{product.name} has been added to your cart")
    return redirect('core:product_detail', pk=product.id)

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