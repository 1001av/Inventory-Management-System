"""
Management command to seed the database with realistic test data:
- 8 categories
- 12 suppliers
- 100 products (spread across categories/suppliers, with varied stock levels
  including some intentionally low-stock / out-of-stock for testing alerts)
- ~150 stock transactions tied to those products

Usage:
    python manage.py seed_data
    python manage.py seed_data --flush   # wipe existing seeded data first
"""

import random
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

from inventory.models import Category, Supplier, Product, StockTransaction

User = get_user_model()


CATEGORIES = [
    ("Electronics", "Consumer electronics and gadgets"),
    ("Office Supplies", "Stationery, paper goods, and desk accessories"),
    ("Furniture", "Office and warehouse furniture"),
    ("Tools & Hardware", "Hand tools, fasteners, and hardware"),
    ("Packaging", "Boxes, tape, and shipping materials"),
    ("Cleaning Supplies", "Janitorial and cleaning products"),
    ("Safety Equipment", "PPE and workplace safety gear"),
    ("Kitchen & Pantry", "Breakroom and pantry supplies"),
]

SUPPLIERS = [
    ("Tech Distributors Ltd", "John Carter", "john.carter@techdist.com", "+1-202-555-0142"),
    ("Global Office Supply Co", "Maria Gonzalez", "maria.g@globaloffice.com", "+1-202-555-0156"),
    ("Sterling Furniture Group", "David Kim", "d.kim@sterlingfurn.com", "+1-202-555-0119"),
    ("Apex Hardware Wholesale", "Priya Sharma", "priya.sharma@apexhw.com", "+1-202-555-0188"),
    ("PackRight Solutions", "Tom Becker", "tom.becker@packright.com", "+1-202-555-0173"),
    ("CleanPro Industrial", "Lisa Tran", "lisa.tran@cleanpro.com", "+1-202-555-0164"),
    ("SafeGuard Equipment Inc", "Marcus Webb", "marcus.webb@safeguard.com", "+1-202-555-0191"),
    ("Pantry Plus Distributors", "Angela Ross", "angela.ross@pantryplus.com", "+1-202-555-0177"),
    ("NorthStar Electronics", "Kevin Liu", "kevin.liu@northstar.com", "+1-202-555-0133"),
    ("Premier Office Outfitters", "Sandra Mills", "sandra.mills@premieroffice.com", "+1-202-555-0145"),
    ("Ironclad Tools Co", "Rafael Ortiz", "rafael.ortiz@ironcladtools.com", "+1-202-555-0162"),
    ("EcoPack Supplies", "Nina Patel", "nina.patel@ecopack.com", "+1-202-555-0198"),
]

# Product templates per category: (name, base_price_range, sku_prefix)
PRODUCT_TEMPLATES = {
    "Electronics": [
        "Wireless Mouse", "Mechanical Keyboard", "USB-C Hub", "27\" Monitor",
        "Webcam HD 1080p", "Noise-Cancelling Headset", "Laptop Stand",
        "Wireless Charger Pad", "Portable SSD 1TB", "HDMI Cable 2m",
        "Bluetooth Speaker", "Power Bank 20000mAh", "Ethernet Switch 8-Port",
    ],
    "Office Supplies": [
        "A4 Copy Paper Ream", "Ballpoint Pen Box", "Sticky Notes Pack",
        "Stapler Heavy Duty", "Binder Clips Set", "Whiteboard Markers",
        "Manila Folders Box", "Desk Organizer Tray", "Highlighter Set",
        "Notebook Spiral A5", "Correction Tape Roll", "Envelope Pack #10",
    ],
    "Furniture": [
        "Ergonomic Office Chair", "Standing Desk", "Filing Cabinet 3-Drawer",
        "Bookshelf 5-Tier", "Conference Table", "Reception Sofa",
        "Monitor Arm Mount", "Cubicle Partition Panel", "Office Stool",
    ],
    "Tools & Hardware": [
        "Cordless Drill", "Hammer 16oz", "Screwdriver Set 20pc",
        "Adjustable Wrench", "Tape Measure 25ft", "Hex Key Set",
        "Utility Knife", "Safety Glasses Clear", "Work Gloves Pair",
        "Hacksaw", "Level Tool 24in",
    ],
    "Packaging": [
        "Corrugated Box Medium", "Packing Tape Roll", "Bubble Wrap Roll",
        "Shipping Labels 100pk", "Stretch Film Roll", "Poly Mailers 10x13",
        "Foam Packing Peanuts", "Strapping Tape Heavy",
    ],
    "Cleaning Supplies": [
        "Disinfectant Spray", "Microfiber Cloth Pack", "Mop Bucket Combo",
        "Trash Bags 13gal Box", "Glass Cleaner Spray", "Floor Cleaner Concentrate",
        "Paper Towel Case", "Hand Sanitizer 1L",
    ],
    "Safety Equipment": [
        "Hard Hat", "Hi-Vis Safety Vest", "Steel Toe Boots",
        "Safety Goggles", "Ear Protection Muffs", "First Aid Kit",
        "Fire Extinguisher ABC", "Respirator Mask N95 Box",
    ],
    "Kitchen & Pantry": [
        "Coffee Pods Box 24ct", "Paper Cups Sleeve", "Plastic Cutlery Set",
        "Bottled Water Case", "Tea Bags Assorted Box", "Sugar Packets Box",
        "Napkins Pack", "Snack Variety Box",
    ],
}

TRANSACTION_TYPES_WEIGHTED = (
    ["PURCHASE"] * 4 + ["SALE"] * 5 + ["RETURN"] * 1 +
    ["ADJUSTMENT"] * 1 + ["WRITE_OFF"] * 1
)


class Command(BaseCommand):
    help = "Seed the database with realistic test data (categories, suppliers, 100 products, transactions)."

    def add_arguments(self, parser):
        parser.add_argument(
            '--flush',
            action='store_true',
            help='Delete existing Category/Supplier/Product/StockTransaction rows before seeding.',
        )

    def handle(self, *args, **options):
        if options['flush']:
            self.stdout.write(self.style.WARNING('Flushing existing inventory data...'))
            StockTransaction.objects.all().delete()
            Product.objects.all().delete()
            Supplier.objects.all().delete()
            Category.objects.all().delete()

        admin_user = User.objects.filter(is_superuser=True).first()
        if not admin_user:
            self.stdout.write(self.style.ERROR(
                'No superuser found. Create one first with: python manage.py createsuperuser'
            ))
            return

        categories = self._seed_categories()
        suppliers = self._seed_suppliers()
        products = self._seed_products(categories, suppliers)
        txn_count = self._seed_transactions(products, admin_user)

        self.stdout.write(self.style.SUCCESS(
            f'\nDone!\n'
            f'  Categories:   {len(categories)}\n'
            f'  Suppliers:    {len(suppliers)}\n'
            f'  Products:     {len(products)}\n'
            f'  Transactions: {txn_count}\n'
        ))

    def _seed_categories(self):
        self.stdout.write('Seeding categories...')
        created = []
        for name, description in CATEGORIES:
            cat, _ = Category.objects.get_or_create(
                name=name, defaults={'description': description}
            )
            created.append(cat)
        return created

    def _seed_suppliers(self):
        self.stdout.write('Seeding suppliers...')
        created = []
        for name, contact, email, phone in SUPPLIERS:
            sup, _ = Supplier.objects.get_or_create(
                email=email,
                defaults={
                    'name': name,
                    'contact_name': contact,
                    'phone': phone,
                    'address': f'{random.randint(100,999)} Industrial Pkwy, Suite {random.randint(100,400)}',
                    'is_active': random.random() > 0.08,  # ~8% inactive
                },
            )
            created.append(sup)
        return created

    def _seed_products(self, categories, suppliers):
        self.stdout.write('Seeding 100 products...')
        cat_by_name = {c.name: c for c in categories}
        products = []
        sku_counter = {}

        # Flatten all (category_name, product_name) pairs, then cycle/extend to 100
        all_pairs = []
        for cat_name, names in PRODUCT_TEMPLATES.items():
            for n in names:
                all_pairs.append((cat_name, n))

        # Repeat with variant suffixes (sizes/colors) to reach 100 unique SKUs
        variants = ["", " - Black", " - White", " - Large", " - Pro", " - V2", " - Compact"]
        pool = []
        i = 0
        while len(pool) < 100:
            cat_name, base_name = all_pairs[i % len(all_pairs)]
            variant = variants[(i // len(all_pairs)) % len(variants)]
            pool.append((cat_name, f'{base_name}{variant}'))
            i += 1
        pool = pool[:100]

        existing_skus = set(Product.objects.values_list('sku', flat=True))

        for cat_name, product_name in pool:
            category = cat_by_name[cat_name]
            supplier = random.choice(suppliers) if random.random() > 0.05 else None

            prefix = ''.join(w[0] for w in cat_name.split())[:3].upper()
            sku_counter[prefix] = sku_counter.get(prefix, 0) + 1
            sku = f'{prefix}-{sku_counter[prefix]:04d}'
            while sku in existing_skus:
                sku_counter[prefix] += 1
                sku = f'{prefix}-{sku_counter[prefix]:04d}'
            existing_skus.add(sku)

            unit_price = Decimal(str(round(random.uniform(2.50, 899.99), 2)))
            threshold = random.choice([5, 10, 15, 20, 25])

            # Distribute stock levels: ~10% out of stock, ~15% low stock, rest healthy
            roll = random.random()
            if roll < 0.10:
                stock = 0
            elif roll < 0.25:
                stock = random.randint(1, threshold)
            else:
                stock = random.randint(threshold + 1, threshold * 10)

            product = Product.objects.create(
                name=product_name,
                sku=sku,
                description=f'{product_name} — sourced for {cat_name.lower()} inventory.',
                unit_price=unit_price,
                quantity_in_stock=stock,
                low_stock_threshold=threshold,
                is_active=random.random() > 0.05,  # ~5% inactive
                category=category,
                supplier=supplier,
            )
            products.append(product)

        return products

    def _seed_transactions(self, products, user):
        self.stdout.write('Seeding stock transactions...')
        count = 0
        now = timezone.now()

        # Give ~70% of products a transaction history
        sample_products = random.sample(products, k=int(len(products) * 0.7))

        for product in sample_products:
            num_txns = random.randint(1, 4)
            running_stock = max(0, product.quantity_in_stock - random.randint(0, 30))

            for n in range(num_txns):
                txn_type = random.choice(TRANSACTION_TYPES_WEIGHTED)

                if txn_type in ('PURCHASE', 'RETURN'):
                    qty = random.randint(5, 60)
                elif txn_type in ('SALE', 'WRITE_OFF'):
                    qty = -min(random.randint(1, 25), running_stock + 5)
                else:  # ADJUSTMENT
                    qty = random.choice([-1, 1]) * random.randint(1, 10)

                before = running_stock
                after = max(0, before + qty)
                running_stock = after

                days_ago = random.randint(0, 90)
                created_at = now - timedelta(days=days_ago, hours=random.randint(0, 23))

                StockTransaction.objects.create(
                    product=product,
                    transaction_type=txn_type,
                    quantity=qty,
                    quantity_before=before,
                    quantity_after=after,
                    reference_number=f'{txn_type[:2]}-{random.randint(10000,99999)}',
                    notes='',
                    created_by=user,
                    created_at=created_at,
                )
                count += 1

        return count