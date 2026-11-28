import json
from pathlib import Path

from django.core.management.base import BaseCommand

from salon.models import Car

JSON_PATH = Path("data/cars.json")


class Command(BaseCommand):
    help = "Импорт автомобилей из data/cars.json"

    def handle(self, *args, **options):
        if not JSON_PATH.exists():
            self.stderr.write(f"Файл не найден: {JSON_PATH.resolve()}")
            return

        with JSON_PATH.open(encoding="utf-8") as f:
            payload = json.load(f)

        cars = payload["cars"]
        created = 0
        skipped = 0

        for item in cars:
            _, was_created = Car.objects.get_or_create(
                firm=item["firm"],
                model=item["model"],
                year=item["year"],
                defaults={
                    "power": item["power"],
                    "color": item["color"],
                    "price": item["price"],
                },
            )
            if was_created:
                created += 1
            else:
                skipped += 1

        self.stdout.write(self.style.SUCCESS(
            f"Импорт завершён. Создано: {created}, пропущено (уже есть): {skipped}"
        ))