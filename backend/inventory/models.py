from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django.utils.text import slugify

User = get_user_model()


class TimestampMixin(models.Model):
    """Abstract base that adds created_at and updated_at to any model."""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Category(TimestampMixin):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = 'categories'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Supplier(TimestampMixin):
    name = models.CharField(max_length=200)
    contact_name = models.CharField(max_length=150, blank=True)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Product(TimestampMixin):
    name = models.CharField(max_length=255)
    sku = models.CharField(
        max_length=100, unique=True, verbose_name='SKU',
        help_text='Stock Keeping Unit — unique product identifier'
    )
    description = models.TextField(blank=True)
    unit_price = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    quantity_in_stock = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(
        default=10,
        help_text='Alert when stock falls at or below this value'
    )
    is_active = models.BooleanField(default=True)

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,         # Prevent accidental category deletion
        related_name='products'
    )
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.PROTECT,
        related_name='products',
        null=True, blank=True
    )

    class Meta:
        ordering = ['name']

    @property
    def is_low_stock(self) -> bool:
        """Returns True when the product needs restocking."""
        return self.quantity_in_stock <= self.low_stock_threshold

    def __str__(self):
        return f'{self.name} ({self.sku})'


class StockTransaction(models.Model):
    """
    Immutable ledger of every inventory movement.
    Never edit or delete rows — append only.
    """

    class TransactionType(models.TextChoices):
        PURCHASE   = 'PURCHASE',   'Purchase (stock in)'
        SALE       = 'SALE',       'Sale (stock out)'
        ADJUSTMENT = 'ADJUSTMENT', 'Manual adjustment'
        RETURN     = 'RETURN',     'Customer return'
        WRITE_OFF  = 'WRITE_OFF',  'Write-off / damage'
        TRANSFER   = 'TRANSFER',   'Warehouse transfer'

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='transactions'
    )
    transaction_type = models.CharField(
        max_length=20,
        choices=TransactionType.choices
    )
    quantity = models.IntegerField(
        help_text='Positive = stock in, Negative = stock out'
    )
    quantity_before = models.PositiveIntegerField(
        help_text='Snapshot of stock level before this transaction'
    )
    quantity_after = models.PositiveIntegerField(
        help_text='Snapshot of stock level after this transaction'
    )
    reference_number = models.CharField(
        max_length=100, blank=True,
        help_text='PO number, invoice number, or other external reference'
    )
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='stock_transactions'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return (
            f'{self.get_transaction_type_display()} | '
            f'{self.product.sku} | qty: {self.quantity:+d}'
        )