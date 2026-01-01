from django.urls import path
from . import views

app_name = "orders"

urlpatterns = [
    path("", views.OrderListView.as_view(), name="order_list"),
    path("<int:pk>/", views.OrderDetailView.as_view(), name="order_detail"),
    path("create/", views.OrderCreateView.as_view(), name="order_create"),

    # Invoice
    path("<int:pk>/invoice/", views.order_invoice_view, name="order_invoice"),
    
    # Cart & Checkout
    path("cart/", views.cart_view, name="cart"),
    path('my-orders/', views.my_orders_view, name='my_orders'),
    path('order/<int:order_id>/', views.order_detail_view, name='order-detail'),
    # HAPA NI SHOPKEEPER ANA MANAGE ORDER ZOTE 
    path("manage/", views.manage_orders_view, name="manage_orders"),
    path("<int:order_id>/update-status/", views.update_order_status, name="update_order_status"),
    path("history/", views.delivered_orders_history, name="delivered_orders_history"),

    path("checkout/", views.checkout_view, name="checkout"),
]
