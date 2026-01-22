from django.core.management.base import BaseCommand
from flashmart.models import Category, Product
from django.core.files import File
import os
import random
from django.conf import settings

class Command(BaseCommand):
    help = "Seed products with random prices and quantity"

    def handle(self, *args, **kwargs):
        BASE_DIR = settings.BASE_DIR


        IMAGE_ROOT = os.path.join(BASE_DIR, 'Prj_img')

        if not os.path.exists(IMAGE_ROOT):
            self.stdout.write(self.style.ERROR("Prj_img folder not found"))
            return

        for category_folder in os.listdir(IMAGE_ROOT):
            category_path = os.path.join(IMAGE_ROOT, category_folder)

            if not os.path.isdir(category_path):
                continue

            try:
                category = Category.objects.get(name__iexact=category_folder)
            except Category.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f"Category '{category_folder}' not found")
                )
                continue

            created_count = 0

            for image_name in os.listdir(category_path):
                if not image_name.lower().endswith(('.jpg', '.jpeg', '.png')):
                    continue

                
                original_price = random.randint(500, 5000)
                discount_percent = random.randint(10, 40)
                selling_price = int(
                    original_price - (original_price * discount_percent / 100)
                )
                quantity = random.randint(1, 100)

                image_path = os.path.join(category_path, image_name)

                if Product.objects.filter(
                    name=image_name, category=category
                ).exists():
                    continue

                with open(image_path, 'rb') as img:
                    Product.objects.create(
                        category=category,
                        name=image_name.replace('_', ' ').split('.')[0],
                        vendor="FlashMart",
                        prodect_image=File(img, name=image_name),
                        quantity=quantity,
                        original_prize=original_price,
                        selling_prize=selling_price,
                        description=f"{category.name} sample product",
                        status=False,
                        trending=random.choice([True, False])
                    )

                created_count += 1

            self.stdout.write(
                self.style.SUCCESS(
                    f"{created_count} products inserted for {category.name}"
                )
            )

        self.stdout.write(self.style.SUCCESS("✅ PRODUCT SEEDING COMPLETED"))
