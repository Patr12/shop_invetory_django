# inventory2/urls.py
from django.urls import path
from . import views

app_name = "inventory2"

urlpatterns = [
    path("", views.ProductListView.as_view(), name="product_list"),
    path("product_manage_list/", views.ProductListManageView.as_view(), name="product_manage_list"),
    path("product/<int:pk>/", views.ProductDetailView.as_view(), name="product_detail"),
    path("product/add/", views.ProductCreateView.as_view(), name="product_add"),
    path("product/<int:pk>/edit/", views.ProductUpdateView.as_view(), name="product_edit"),
    path('<int:pk>/update/', views.ProductUpdateView.as_view(), name='product_update'),  # <- add this
    path('<int:pk>/generate-qr/', views.generate_qr, name='generate_qr'),  # <- Add this

    path("report/", views.inventory_report_view, name="report"),
    # For shopkeeper direct sales
    path("new/", views.new_sale, name="new_sale"),
    path("sales/history/", views.sales_history, name="sales_history"),
    path("inventory/add-stock/<int:product_id>/", views.add_stock, name="add_stock"),  # Kuongeza stock

    path("new/", views.create_direct_order, name="create_direct_order"),  # Unda order mpya kwa mteja aliye duka
    path("inventory/", views.manage_inventory, name="manage_inventory"),
    path("inventory/add/", views.add_inventory, name="add_inventory"),
    # manager page 
    path("inventory/sales_report_view", views.sales_report_view, name="sales_report"),
    
    # kuweka views ya category 
    path('category/<slug:slug>/', views.category_products, name='category_products'),
]
