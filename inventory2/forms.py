from django import forms
from .models import Product, Category

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description', 'parent', 'slug', 'is_active']

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        # usiweke 'sku' hapa kwa sababu inajazwa automatic kwenye save()
        fields = [
            'name',
            'description',
            'category',
            'barcode',
            'qr_code',
            'unit_price',
            'cost_price',
            'reorder_level',
            'is_active'
        ]
