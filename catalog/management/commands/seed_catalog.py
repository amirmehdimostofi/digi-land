"""Seed Digi Land with 90 digital products and local product images."""

from __future__ import annotations

import urllib.request
from decimal import Decimal
from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from PIL import Image, ImageDraw, ImageFont

from catalog.models import Category, Product, ProductImage

# Remote sources — downloaded once into MEDIA_ROOT/products for reliable loading
IMAGE_SOURCES = {
    "phone": [
        "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1592899677977-9c10ca588bbd?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1580910051074-3eb694886505?auto=format&fit=crop&w=900&q=80",
    ],
    "laptop": [
        "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1525547719571-a2d4ac882e75?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&w=900&q=80",
    ],
    "headphones": [
        "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1484704849700-f032a568e944?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1546435770-a3e426bf472b?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1618366712010-f4ae9c647dcb?auto=format&fit=crop&w=900&q=80",
    ],
    "watch": [
        "https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1579586337278-3befd40fd17a?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1434493789847-2f02dc6ca35d?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1508685096489-7aacd43bd3b1?auto=format&fit=crop&w=900&q=80",
    ],
    "tablet": [
        "https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1561154464-82e9adf32764?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1585790050230-5dd28404fabb?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1589739900243-4b52cd9dd8df?auto=format&fit=crop&w=900&q=80",
    ],
    "camera": [
        "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1502920917128-1aa500764cbd?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1495707902641-75cac588d2e9?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1606983340126-99ab4feaa64a?auto=format&fit=crop&w=900&q=80",
    ],
    "console": [
        "https://images.unsplash.com/photo-1606144042614-b2417e99c4e3?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1593305841991-05c297ba4575?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1612287230202-1ff1d85d1bdf?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1605901309584-818e25960b8f?auto=format&fit=crop&w=900&q=80",
    ],
    "speaker": [
        "https://images.unsplash.com/photo-1545454675-3531b543be5d?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1589003077984-894e133dabab?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1558537348-c3e8c82ba0d0?auto=format&fit=crop&w=900&q=80",
    ],
    "drone": [
        "https://images.unsplash.com/photo-1473968512647-3e447244af8f?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1507582020474-9a35b7d455d9?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1527979809431-ea3b5f29bcf0?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1579829366248-204fe8413f31?auto=format&fit=crop&w=900&q=80",
    ],
    "accessory": [
        "https://images.unsplash.com/photo-1583394838336-acd977736f90?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1593642632823-8f785ba67e45?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1625948515291-69613efd103f?auto=format&fit=crop&w=900&q=80",
        "https://images.unsplash.com/photo-1572569511254-d8f925fe2cbb?auto=format&fit=crop&w=900&q=80",
    ],
}

CATEGORY_COLORS = {
    "phone": ((3, 105, 161), (8, 145, 178)),
    "laptop": ((15, 23, 42), (51, 65, 85)),
    "headphones": ((88, 28, 135), (124, 58, 237)),
    "watch": ((4, 120, 87), (16, 185, 129)),
    "tablet": ((30, 64, 175), (59, 130, 246)),
    "camera": ((127, 29, 29), (185, 28, 28)),
    "console": ((67, 56, 202), (99, 102, 241)),
    "speaker": ((9, 84, 110), (14, 165, 233)),
    "drone": ((21, 94, 117), (34, 211, 238)),
    "accessory": ((71, 85, 105), (148, 163, 184)),
}

CATEGORIES = [
    ("Smartphones", "گوشی هوشمند", "phone"),
    ("Laptops", "لپ‌تاپ", "laptop"),
    ("Audio", "صوتی", "headphones"),
    ("Wearables", "پوشیدنی", "watch"),
    ("Tablets", "تبلت", "tablet"),
    ("Cameras", "دوربین", "camera"),
    ("Gaming", "گیمینگ", "console"),
    ("Smart Home", "خانه هوشمند", "speaker"),
    ("Drones", "پهپاد", "drone"),
]

PRODUCT_BLUEPRINTS = [
    ("Nova X Pro 5G Smartphone 256GB Midnight", "گوشی Nova X Pro 5G حافظه ۲۵۶ گیگ", 0, 899, 0.88, "phone"),
    ("Pulse Air True Wireless Earbuds", "ایرباد بی‌سیم Pulse Air", 2, 129, 0.79, "headphones"),
    ("AeroBook 14 Ultrabook Intel Core Ultra", "لپ‌تاپ AeroBook 14 اولترابوک", 1, 1299, None, "laptop"),
    ("Orbit Watch Series 7 GPS Aluminum", "ساعت هوشمند Orbit سری ۷", 3, 349, 0.85, "watch"),
    ("Canvas Tab 11 OLED 128GB Wi-Fi", "تبلت Canvas Tab 11 اولد", 4, 599, 0.9, "tablet"),
    ("Lumina Mirrorless Camera 24MP Kit", "دوربین بدون آینه Lumina ۲۴ مگاپیکسل", 5, 1099, None, "camera"),
    ("Horizon Play Console 1TB White", "کنسول Horizon Play یک ترابایت", 6, 499, 0.92, "console"),
    ("EchoBeam Portable Smart Speaker", "اسپیکر هوشمند قابل حمل EchoBeam", 7, 179, 0.8, "speaker"),
    ("SkyScout Mini Drone 4K", "پهپاد SkyScout مینی ۴K", 8, 749, None, "drone"),
    ("VoltCharge MagSafe Power Bank 10000mAh", "پاوربانک مغناطیسی VoltCharge", 0, 59, 0.75, "accessory"),
]


def build_catalog_items(count: int = 90) -> list[dict]:
    items = []
    for i in range(count):
        base = PRODUCT_BLUEPRINTS[i % len(PRODUCT_BLUEPRINTS)]
        edition = (i // len(PRODUCT_BLUEPRINTS)) + 1
        title = base[0] if edition == 1 else f"{base[0]} · Edition {edition}"
        title_fa = base[1] if edition == 1 else f"{base[1]} · نسخه {edition}"
        price = Decimal(str(base[3] + (i % 7) * 10))
        sale = None
        if base[4] is not None and i % 3 != 0:
            sale = (price * Decimal(str(base[4]))).quantize(Decimal("0.01"))
        items.append(
            {
                "title": title,
                "title_fa": title_fa,
                "category_index": base[2],
                "price": price,
                "sale_price": sale,
                "image_key": base[5],
                "index": i + 1,
            }
        )
    return items


def _media_products_dir() -> Path:
    path = Path(settings.MEDIA_ROOT) / "products"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _write_fallback_image(dest: Path, category_key: str, label: str) -> None:
    top, bottom = CATEGORY_COLORS.get(category_key, ((15, 23, 42), (14, 165, 233)))
    img = Image.new("RGB", (900, 900), top)
    draw = ImageDraw.Draw(img)
    for y in range(900):
        ratio = y / 899
        color = tuple(int(top[i] * (1 - ratio) + bottom[i] * ratio) for i in range(3))
        draw.line([(0, y), (900, y)], fill=color)
    draw.rounded_rectangle((80, 80, 820, 820), radius=48, outline=(255, 255, 255), width=4)
    text = label.replace("_", " ").title()
    font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((900 - tw) / 2, (900 - th) / 2), text, fill=(255, 255, 255), font=font)
    img.save(dest, format="JPEG", quality=88)


def _download_image(url: str, dest: Path) -> bool:
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "DigiLandSeed/1.0 (local catalog seeding)",
                "Accept": "image/*,*/*;q=0.8",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as response:
            data = response.read()
        if len(data) < 1000:
            return False
        image = Image.open(BytesIO(data)).convert("RGB")
        image = image.resize((900, 900), Image.Resampling.LANCZOS)
        image.save(dest, format="JPEG", quality=88)
        return True
    except Exception:
        return False


def ensure_local_images(stdout=None) -> dict[str, list[str]]:
    """Download (or generate) local images and return media URLs per category."""
    products_dir = _media_products_dir()
    local_map: dict[str, list[str]] = {}
    for key, urls in IMAGE_SOURCES.items():
        paths: list[str] = []
        for idx, url in enumerate(urls, start=1):
            filename = f"{key}-{idx}.jpg"
            dest = products_dir / filename
            if not dest.exists() or dest.stat().st_size < 1000:
                ok = _download_image(url, dest)
                if not ok:
                    if stdout:
                        stdout.write(f"Fallback image for {filename}")
                    _write_fallback_image(dest, key, f"{key} {idx}")
            paths.append(f"{settings.MEDIA_URL}products/{filename}")
        local_map[key] = paths
    return local_map


class Command(BaseCommand):
    help = "Seed 90 digital products with local images and write catalog/fixtures/products.json"

    def add_arguments(self, parser):
        parser.add_argument("--flush", action="store_true", help="Delete existing catalog data first")
        parser.add_argument(
            "--refresh-images",
            action="store_true",
            help="Re-download product images even if files already exist",
        )

    def handle(self, *args, **options):
        if options["refresh_images"]:
            products_dir = _media_products_dir()
            for path in products_dir.glob("*.jpg"):
                path.unlink(missing_ok=True)
            self.stdout.write("Cleared cached product images.")

        if options["flush"]:
            ProductImage.objects.all().delete()
            Product.objects.all().delete()
            Category.objects.all().delete()
            self.stdout.write("Cleared existing catalog data.")

        local_images = ensure_local_images(stdout=self.stdout)

        categories = []
        for name, name_fa, _key in CATEGORIES:
            cat, _ = Category.objects.get_or_create(
                slug=slugify(name),
                defaults={"name": name, "name_fa": name_fa},
            )
            if not cat.name_fa:
                cat.name_fa = name_fa
                cat.save(update_fields=["name_fa"])
            categories.append(cat)

        created = 0
        for item in build_catalog_items(90):
            slug = slugify(f"{item['title']}-{item['index']}")[:220]
            if Product.objects.filter(slug=slug).exists():
                continue
            imgs = local_images[item["image_key"]]
            cover = imgs[(item["index"] - 1) % len(imgs)]
            details = (
                f"{item['title']} is part of Digi Land's digital cargo collection. "
                f"Engineered for everyday performance with reliable battery life, "
                f"modern connectivity, and a clean industrial design. "
                f"Package includes manufacturer accessories and Digi Land quality check."
            )
            details_fa = (
                f"{item['title_fa']} بخشی از مجموعه محموله‌های دیجیتال دیجی‌لند است. "
                f"طراحی‌شده برای استفاده روزمره با باتری قابل اتکا، اتصال مدرن و ظاهر صنعتی تمیز. "
                f"بسته شامل لوازم جانبی سازنده و کنترل کیفیت دیجی‌لند است."
            )
            product = Product.objects.create(
                category=categories[item["category_index"]],
                title=item["title"],
                title_fa=item["title_fa"],
                slug=slug,
                short_description="Premium digital gadget with fast shipping.",
                short_description_fa="گجت دیجیتال پریمیوم با ارسال سریع.",
                details=details,
                details_fa=details_fa,
                price=item["price"],
                sale_price=item["sale_price"],
                cover_image_url=cover,
                stock=40 + (item["index"] % 30),
                is_active=True,
            )
            gallery_urls = [imgs[(item["index"] + offset - 1) % len(imgs)] for offset in range(4)]
            ProductImage.objects.bulk_create(
                [
                    ProductImage(
                        product=product,
                        image_url=url,
                        alt_text=f"{product.title} photo {idx + 1}",
                        sort_order=idx,
                    )
                    for idx, url in enumerate(gallery_urls)
                ]
            )
            created += 1

        fixture_dir = Path(__file__).resolve().parents[2] / "fixtures"
        fixture_dir.mkdir(parents=True, exist_ok=True)
        fixture_path = fixture_dir / "products.json"
        call_command(
            "dumpdata",
            "catalog.Category",
            "catalog.Product",
            "catalog.ProductImage",
            "--indent",
            "2",
            f"--output={fixture_path}",
        )

        self.stdout.write(self.style.SUCCESS(f"Seeded {created} products. Fixture: {fixture_path}"))
        self.stdout.write(self.style.SUCCESS(f"Total products in DB: {Product.objects.count()}"))
        self.stdout.write(self.style.SUCCESS(f"Images directory: {_media_products_dir()}"))
