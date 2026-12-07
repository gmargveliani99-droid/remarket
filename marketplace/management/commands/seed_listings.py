import random
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from marketplace.models import Category, Listing, Tag

User = get_user_model()


class Command(BaseCommand):
    help = "Seeds sample categories, tags, and 10 marketplace listings."

    def add_arguments(self, parser):
        parser.add_argument(
            "--count",
            type=int,
            default=10,
            help="Number of listings to create (default: 10)",
        )

    def handle(self, *args, **options):
        count = options["count"]

        seller, created = User.objects.get_or_create(email="demo.seller@remarket.local")
        if created:
            seller.set_password("DemoPass123!")
            seller.save()

        buyer, buyer_created = User.objects.get_or_create(email="demo.buyer@remarket.local")
        if buyer_created:
            buyer.set_password("DemoPass123!")
            buyer.save()

        category_names = ["Electronics", "Furniture", "Books", "Home & Kitchen", "Sports"]
        categories = [Category.objects.get_or_create(name=name)[0] for name in category_names]

        tag_names = ["Like New", "Discounted", "Negotiable", "Fast Pickup"]
        tags = [Tag.objects.get_or_create(name=name)[0] for name in tag_names]

        sample_items = [
            ("Mechanical Keyboard 75%", "Compact wireless keyboard with tactile switches.", Decimal("85.00"), Decimal("65.00"), Listing.Status.ACTIVE),
            ("Standing Desk Lamp", "Adjustable LED desk lamp with warm and cool modes.", Decimal("40.00"), None, Listing.Status.ACTIVE),
            ("Clean Code Handbook", "Softcover programming reference book in great shape.", Decimal("30.00"), Decimal("20.00"), Listing.Status.ACTIVE),
            ("Espresso Pour-Over Kettle", "Stainless steel gooseneck kettle for home brewing.", Decimal("55.00"), None, Listing.Status.ACTIVE),
            ("Ergonomic Office Chair", "Mesh back chair with lumbar support.", Decimal("190.00"), Decimal("145.00"), Listing.Status.ACTIVE),
            ("Yoga Mat & Blocks Set", "Non-slip mat with two cork blocks.", Decimal("35.00"), None, Listing.Status.ACTIVE),
            ("Portable Bluetooth Speaker", "Water-resistant speaker with 12-hour battery.", Decimal("60.00"), Decimal("45.00"), Listing.Status.SOLD),
            ("Minimalist Bookshelf", "Three-tier oak finish shelf for living room.", Decimal("95.00"), None, Listing.Status.SOLD),
            ("USB-C Docking Hub", "7-in-1 hub with HDMI, USB 3.0, and PD charging.", Decimal("50.00"), Decimal("35.00"), Listing.Status.ACTIVE),
            ("Ceramic Dinnerware Set", "12-piece matte stoneware plates and bowls.", Decimal("75.00"), None, Listing.Status.SOLD),
        ]

        created_count = 0
        for i in range(count):
            title, desc, price, disc_price, status = sample_items[i % len(sample_items)]
            item_title = title if i < len(sample_items) else f"{title} #{i + 1}"
            category = random.choice(categories)

            listing, was_created = Listing.objects.get_or_create(
                title=item_title,
                seller=seller,
                defaults={
                    "description": desc,
                    "price": price,
                    "discount_price": disc_price,
                    "status": status,
                    "buyer": buyer if status == Listing.Status.SOLD else None,
                    "category": category,
                },
            )
            if was_created:
                listing.tags.set(random.sample(tags, k=2))
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f"Seeded {created_count} listings."))