from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from .models import Product, Category
from io import BytesIO
from django.core.files.base import ContentFile
import qrcode

@receiver(pre_save, sender=Product)
def assign_sku(sender, instance: Product, **kwargs):
    # SKU format: CAT-0001 style
    if not instance.sku:
        cat = instance.category.name if instance.category else "GEN"
        prefix = (cat[:3] or "GEN").upper()
        # naive incremental per prefix – replace with atomic counter in production
        last = Product.objects.filter(sku__startswith=prefix+"-").order_by("sku").last()
        next_num = 1
        if last:
            try:
                next_num = int(last.sku.split("-")[-1]) + 1
            except Exception:
                next_num = 1
        instance.sku = f"{prefix}-{next_num:04d}"

@receiver(post_save, sender=Product)
def generate_qr(sender, instance: Product, created, **kwargs):
    if created or not instance.qr_code:
        data = f"prod:{instance.sku}"  # can be a deep link or URL
        img = qrcode.make(data)
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        file_png = ContentFile(buffer.getvalue())
        instance.qr_code.save(f"{instance.sku}.png", file_png, save=False)
        instance.save(update_fields=["qr_code"])