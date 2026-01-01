# orders/forms.py
from django import forms
from django.forms import inlineformset_factory
from .models import Order, OrderItem

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["status", "shipping_address", "notes"]

OrderItemFormSet = inlineformset_factory(
    Order, OrderItem,
    fields=["product", "quantity"],
    extra=1,
    can_delete=True
)
