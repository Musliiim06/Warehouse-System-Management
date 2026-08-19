from django.core.management.base import BaseCommand
from wms import services


class Command(BaseCommand):
    help = 'Проверяет остатки на ярусе 01 и создаёт задачи пополнения'

    def handle(self, *args, **options):
        tasks = services.check_and_create_replenishments()
        self.stdout.write(self.style.SUCCESS(f'Создано задач: {len(tasks)}'))
        for t in tasks:
            self.stdout.write(f'  #{t.id} {t.product.sku}: {t.source_location} → {t.target_location}, qty={t.qty}')