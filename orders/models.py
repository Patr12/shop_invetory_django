from django.db import models
# orders/models.py
from django.db import models
from django.core.validators import MinValueValidator
from inventory2.models import Product, StockMovement
from accounts.models import User

# Create your models here.

class Order(models.Model):
    ORDER_STATUS = (
        ('PENDING', 'Pending'),
        ('PROCESSING', 'Processing'),
        ('SHIPPED', 'Shipped'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    )
    
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    order_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='PENDING')
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    shipping_address = models.TextField()

    class Meta:
        ordering = ['-order_date']
    
    def update_total(self):
        self.total = sum(item.subtotal for item in self.items.all())
        self.save()

    def save(self, *args, **kwargs):
        if self.pk:  
            old_status = Order.objects.get(pk=self.pk).status

            # Ikiwa sasa imekuwa DELIVERED na zamani haikuwa
            if self.status == "DELIVERED" and old_status != "DELIVERED":
                for item in self.items.all():
                    inventory = getattr(item.product, "inventory", None)
                    if inventory:
                        if inventory.quantity >= item.quantity:
                            # Punguza stock
                            inventory.quantity -= item.quantity
                            inventory.save()

                            # Rekodi movement
                            StockMovement.objects.create(
                                product=item.product,
                                movement_type="OUT",
                                quantity=item.quantity,
                                reference=f"Order #{self.id}",
                                notes=f"Delivered to {self.customer.username}",
                                created_by=self.customer,
                            )
                        else:
                            raise ValueError(f"Stock haitoshi kwa {item.product.name}")

        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Order #{self.id} - {self.customer.username}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    
    @property
    def subtotal(self):
        return self.quantity * self.unit_price
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update total ya order pekee
        self.order.update_total()
    
    def __str__(self):
        return f"{self.quantity} x {self.product.name} (Order #{self.order.id})"

