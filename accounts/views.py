# accounts/views.py
from rest_framework import viewsets, generics, permissions, status
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action
from django.contrib.auth import login, logout
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from django.utils.timezone import now
from django.db.models import Count, Q, F
from catalog.models import Product
from inventory2.models import Inventory
from orders.models import Order
from .forms import CustomUserCreationForm, UserProfileForm
from .models import User, Role
from .serializers import (
    UserSerializer, 
    RoleSerializer, 
    RegisterSerializer,
    LoginSerializer
)

# API Views
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]

    def get_queryset(self):
        if self.request.user.role.name == 'admin':
            return User.objects.all()
        return User.objects.filter(id=self.request.user.id)

class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        login(request, user)
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user': UserSerializer(user).data,
            'dashboard_url': user.get_dashboard_url()
        })

class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

# Template Views
def register_view(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect(user.get_dashboard_url())
    else:
        form = CustomUserCreationForm()
    return render(request, "accounts/register.html", {"form": form})

def logout_view(request):
    logout(request)
    return redirect('accounts:login')

@login_required
def dashboard_redirect(request):
    return redirect(request.user.get_dashboard_url())

# Dashboard Views
class DashboardMixin(LoginRequiredMixin):
    template_name = None
    role_required = None
    
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        
        if self.role_required and request.user.role.name != self.role_required:
            return redirect('access-denied')
            
        return super().dispatch(request, *args, **kwargs)

class CustomerDashboardView(DashboardMixin, TemplateView):
    template_name = "dashboards/customer.html"
    role_required = 'customer'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add customer-specific context
        return context

class ManagerDashboardView(TemplateView):
    template_name = "dashboards/manager.html"
    role_required = 'manager'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Total products
        context['product_count'] = Product.objects.count()
        
        # Orders today
        today = now().date()
        context['today_orders'] = Order.objects.filter(order_date__date=today).count()
        
        # Low stock products
        context['low_stock'] = Inventory.objects.filter(quantity__lte=F('product__reorder_level')).count()
        
        return context


class ShopkeeperDashboardView(DashboardMixin, TemplateView):
    template_name = "dashboards/shopkeeper.html"
    role_required = 'shopkeeper'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add shopkeeper-specific context
        return context

class AdminDashboardView(DashboardMixin, TemplateView):
    template_name = "dashboards/admin.html"
    role_required = 'admin'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add admin-specific context
        return context
    
@login_required
def profile_view(request):
    user = request.user
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            return redirect('accounts:profile')  # Redirect back to profile page
    else:
        form = UserProfileForm(instance=user)

    return render(request, 'accounts/profile.html', {'form': form})

@login_required
def profile_update_view(request):
    user = request.user
    if request.method == "POST":
        form = UserProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            return redirect('accounts:profile')  # redirect to profile page
    else:
        form = UserProfileForm(instance=user)
    
    return render(request, "accounts/profile_update.html", {"form": form})    