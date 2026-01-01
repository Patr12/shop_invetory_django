from inventory2.models import Product
from .models import HomePageSettings, Service

def get_homepage_context():
    homepage_settings = HomePageSettings.objects.first()
    featured = (
        homepage_settings.feature_products.all()[:8]
        if homepage_settings and homepage_settings.featured_products.exists()

        else Product.objects.filter(is_active=True).order_by('?')[:8]
    )
    return {
        'featured_products': featured,
        'lastest_products': Product.objects.filter(is_active=True).order_by('-created_at')[:8],
        'services': Service.objects.filter(is_active=True)
    }
        