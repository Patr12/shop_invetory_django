from django.views.generic import ListView, DetailView
from .models import Product, Category

class ProductListView(ListView):
    template_name = "catalog/product_list.html"
    paginate_by = 12

    def get_queryset(self):
        qs = Product.objects.filter(is_active=True).select_related("category")
        slug = self.kwargs.get("slug")
        if slug:
            qs = qs.filter(category__slug=slug)
        q = self.request.GET.get("q")
        if q:
            qs = qs.filter(name__icontains=q)
        return qs.order_by("name")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = Category.objects.filter(is_active=True)
        return ctx

class ProductDetailView(DetailView):
    template_name = "catalog/product_detail.html"
    model = Product