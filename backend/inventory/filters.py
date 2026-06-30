import django_filters
from .models import Product, StockTransaction


class ProductFilter(django_filters.FilterSet):
    name            = django_filters.CharFilter(lookup_expr='icontains')
    sku             = django_filters.CharFilter(lookup_expr='icontains')
    min_price       = django_filters.NumberFilter(field_name='unit_price', lookup_expr='gte')
    max_price       = django_filters.NumberFilter(field_name='unit_price', lookup_expr='lte')
    min_stock       = django_filters.NumberFilter(field_name='quantity_in_stock', lookup_expr='gte')
    max_stock       = django_filters.NumberFilter(field_name='quantity_in_stock', lookup_expr='lte')
    low_stock       = django_filters.BooleanFilter(method='filter_low_stock')
    category        = django_filters.NumberFilter(field_name='category__id')
    category_name   = django_filters.CharFilter(field_name='category__name', lookup_expr='icontains')
    supplier        = django_filters.NumberFilter(field_name='supplier__id')

    class Meta:
        model  = Product
        fields = ['is_active', 'category', 'supplier']

    def filter_low_stock(self, queryset, name, value):
        """
        ?low_stock=true  → products at or below their threshold
        ?low_stock=false → products above their threshold
        """
        if value:
            from django.db.models import F
            return queryset.filter(quantity_in_stock__lte=F('low_stock_threshold'))
        return queryset


class StockTransactionFilter(django_filters.FilterSet):
    product         = django_filters.NumberFilter(field_name='product__id')
    product_sku     = django_filters.CharFilter(field_name='product__sku', lookup_expr='icontains')
    transaction_type = django_filters.CharFilter(lookup_expr='exact')
    date_from       = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    date_to         = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    created_by      = django_filters.NumberFilter(field_name='created_by__id')

    class Meta:
        model  = StockTransaction
        fields = ['transaction_type', 'product']