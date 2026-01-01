# inventory/services.py
import qrcode
from io import BytesIO
from django.core.files import File
from django.conf import settings

def generate_qr_code(product):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    
    data = f"Product: {product.name}\nSKU: {product.sku}\nPrice: {product.unit_price}"
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer)
    
    filename = f"qr_{product.sku}.png"
    product.qr_code.save(filename, File(buffer), save=False)
    
    return product.qr_code