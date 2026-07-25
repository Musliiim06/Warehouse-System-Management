from django.db import models

# Create your models here.
class StorageLocation(models.Model):
        # Django автоматически добавит автоинкрементное поле ID (первичный ключ)

        aisle = models.CharField(max_length=2, db_column='Aisle')  # Аллейка (01-10)
        rack = models.CharField(max_length=2, db_column='Rack')    # Стеллаж (01-40)
        cell = models.CharField(max_length=1, db_column='Cell')    # Ячейка (A/B/C)
        shelf = models.CharField(max_length=2, db_column='Shelf')  # Ярус (01, 02, 03)
        verification_code = models.CharField(max_length=3, db_column='VerificationCode') # Проверочныйкод

        class Meta:
            db_table = 'StorageLocations'  # Указываем Django точное имя существующей таблицы в MS SQL
            verbose_name = 'Ячейка хранения'
            verbose_name_plural = 'Ячейки хранения'

        def __str__(self):
            # Красивое текстовое представление адреса, например: "07-23-B-02"
            return f"{self.aisle}-{self.rack}-{self.cell}-{self.shelf}"