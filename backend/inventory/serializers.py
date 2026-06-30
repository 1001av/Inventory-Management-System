from django.db import transaction
from rest_framework import serializers
from .models import Category, Supplier, Product, StockTransaction


class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'description',
            'product_count', 'created_at',
        ]
        read_only_fields = ['slug', 'created_at']


# ── Supplier ───────────────────────────────────────────────────────────────────

class SupplierSerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Supplier
        fields = [
            'id', 'name', 'contact_name', 'email',
            'phone', 'address', 'is_active',
            'product_count', 'created_at',
        ]
        read_only_fields = ['created_at']


# ── Product ────────────────────────────────────────────────────────────────────

class ProductReadSerializer(serializers.ModelSerializer):
    category    = CategorySerializer(read_only=True)
    supplier    = SupplierSerializer(read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)

    # ── Computed columns ───────────────────────────────────────────
    total_stock_value = serializers.SerializerMethodField()
    stock_status      = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'sku', 'description',
            'unit_price', 'quantity_in_stock', 'low_stock_threshold',
            'is_low_stock', 'is_active',
            'category', 'supplier',
            # computed
            'total_stock_value',
            'stock_status',
            'created_at', 'updated_at',
        ]

    def get_total_stock_value(self, obj) -> float:
        """unit_price × quantity_in_stock"""
        return round(float(obj.unit_price) * obj.quantity_in_stock, 2)

    def get_stock_status(self, obj) -> str:
        """Human-readable stock status label"""
        if obj.quantity_in_stock == 0:
            return 'out_of_stock'
        if obj.quantity_in_stock <= obj.low_stock_threshold:
            return 'low_stock'
        return 'in_stock'


class ProductWriteSerializer(serializers.ModelSerializer):
    """
    Used for POST/PUT/PATCH — accepts flat FK ids for category & supplier.
    """
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'sku', 'description',
            'unit_price', 'quantity_in_stock', 'low_stock_threshold',
            'is_active', 'category', 'supplier',
        ]

    def validate_sku(self, value):
        """Ensure SKU is uppercase and unique (excluding current instance)."""
        value = value.strip().upper()
        qs = Product.objects.filter(sku=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                f'A product with SKU "{value}" already exists.'
            )
        return value

    def validate_unit_price(self, value):
        if value < 0:
            raise serializers.ValidationError('Unit price cannot be negative.')
        return value

    def to_representation(self, instance):
        """After write, return the full nested representation."""
        return ProductReadSerializer(instance, context=self.context).data


# ── Stock Transaction ──────────────────────────────────────────────────────────

class StockTransactionSerializer(serializers.ModelSerializer):
    """
    Creating a transaction automatically updates the product's stock level
    inside an atomic database transaction — no partial updates possible.
    """
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku  = serializers.CharField(source='product.sku',  read_only=True)
    created_by_username = serializers.CharField(
        source='created_by.username', read_only=True
    )
    transaction_type_display = serializers.CharField(
        source='get_transaction_type_display', read_only=True
    )

    class Meta:
        model = StockTransaction
        fields = [
            'id', 'product', 'product_name', 'product_sku',
            'transaction_type', 'transaction_type_display',
            'quantity', 'quantity_before', 'quantity_after',
            'reference_number', 'notes',
            'created_by', 'created_by_username', 'created_at',
        ]
        read_only_fields = [
            'quantity_before', 'quantity_after',
            'created_by', 'created_at',
        ]

    def validate(self, attrs):
        product = attrs.get('product')
        quantity = attrs.get('quantity', 0)
        transaction_type = attrs.get('transaction_type')

        # Stock-out types must have negative quantity
        stock_out_types = {
            StockTransaction.TransactionType.SALE,
            StockTransaction.TransactionType.WRITE_OFF,
        }
        if transaction_type in stock_out_types and quantity > 0:
            attrs['quantity'] = -abs(quantity)

        # Stock-in types must have positive quantity
        stock_in_types = {
            StockTransaction.TransactionType.PURCHASE,
            StockTransaction.TransactionType.RETURN,
        }
        if transaction_type in stock_in_types and quantity < 0:
            attrs['quantity'] = abs(quantity)

        # Prevent stock going negative
        projected = product.quantity_in_stock + attrs['quantity']
        if projected < 0:
            raise serializers.ValidationError({
                'quantity': (
                    f'Insufficient stock. Available: {product.quantity_in_stock}, '
                    f'Requested: {abs(attrs["quantity"])}'
                )
            })

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        product = validated_data['product']

        # Lock the product row to prevent race conditions
        product = Product.objects.select_for_update().get(pk=product.pk)

        validated_data['quantity_before'] = product.quantity_in_stock
        validated_data['quantity_after']  = product.quantity_in_stock + validated_data['quantity']
        validated_data['created_by']      = self.context['request'].user

        # Update the product stock level
        product.quantity_in_stock = validated_data['quantity_after']
        product.save(update_fields=['quantity_in_stock', 'updated_at'])

        return super().create(validated_data)