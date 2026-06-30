from django.contrib import admin
from .models import Category, Supplier, Product, StockTransaction


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact_name', 'email', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'email')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'sku', 'category', 'supplier',
        'quantity_in_stock', 'low_stock_threshold',
        'unit_price', 'is_active', 'is_low_stock'
    )
    list_filter = ('is_active', 'category', 'supplier')
    search_fields = ('name', 'sku')
    readonly_fields = ('created_at', 'updated_at')

    @admin.display(boolean=True, description='Low stock?')
    def is_low_stock(self, obj):
        return obj.is_low_stock


@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    list_display = (
        'product', 'transaction_type', 'quantity',
        'quantity_before', 'quantity_after',
        'reference_number', 'created_by', 'created_at'
    )
    list_filter = ('transaction_type',)
    search_fields = ('product__name', 'product__sku', 'reference_number')
    readonly_fields = (
        'product', 'transaction_type', 'quantity',
        'quantity_before', 'quantity_after', 'created_by', 'created_at'
    )  # Transactions are append-only — no edits in admin

    def has_change_permission(self, request, obj=None):
        return False  # Enforce immutability