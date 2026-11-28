import json
import random
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from salon.models import Car, Dealer

JSON_PATH = Path("data/dilers.json")


class Command(BaseCommand):
    help = "Импорт дилеров из data/dilers.json и случайное распределение машин"

    def handle(self, *args, **options):
        if not JSON_PATH.exists():
            self.stderr.write(f"Файл не найден: {JSON_PATH.resolve()}")
            return

        with JSON_PATH.open(encoding="utf-8") as f:
            dealers_data = json.load(f)

        # 1. Импорт дилеров (идемпотентно по Name)
        created = 0
        skipped = 0
        for item in dealers_data:
            _, was_created = Dealer.objects.get_or_create(
                name=item["Name"],
                defaults={
                    "city": item["City"],
                    "address": item.get("Address", ""),
                    "area": item.get("Area", ""),
                    "rating": item["Rating"],
                },
            )
            if was_created:
                created += 1
            else:
                skipped += 1

        self.stdout.write(self.style.SUCCESS(
            f"Дилеры: создано {created}, пропущено {skipped}"
        ))

        # 2. Случайное распределение машин по дилерам (ЛР2)
        dealer_ids = list(Dealer.objects.values_list("id", flat=True))
        if not dealer_ids:
            self.stderr.write("Нет дилеров — некому распределять машины")
            return

        cars_without_dealer = list(Car.objects.filter(dealer__isnull=True))
        with transaction.atomic():
            for car in cars_without_dealer:
                car.dealer_id = random.choice(dealer_ids)
                car.save(update_fields=["dealer"])

        self.stdout.write(self.style.SUCCESS(
            f"Распределено машин: {len(cars_without_dealer)}"
        ))