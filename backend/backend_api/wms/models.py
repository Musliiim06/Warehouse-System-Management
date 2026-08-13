from django.db import models

# 1. Ячейки хранения
class StorageLocation(models.Model):
    aisle = models.CharField(max_length=2, db_column='Aisle')             # Аллейка (01-10)
    rack = models.CharField(max_length=2, db_column='Rack')               # Стеллаж (01-40)
    cell = models.CharField(max_length=1, db_column='Cell')               # Ячейка (A/B/C)
    shelf = models.CharField(max_length=2, db_column='Shelf')             # Ярус (01-03)
    verification_code = models.CharField(max_length=3, db_column='VerificationCode') # Проверочный код

    class Meta:
        db_table = 'StorageLocations'
        verbose_name = 'Ячейка хранения'
        verbose_name_plural = 'Ячейки хранения'

    def __str__(self):
        return f"{self.aisle}-{self.rack}-{self.cell}-{self.shelf}"


# 2. Товары
class Product(models.Model):
    sku = models.CharField(max_length=50, db_column='SKU', unique=True)
    name = models.CharField(max_length=255, db_column='Name')
    length_cm = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column='Length_cm')
    width_cm = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column='Width_cm')
    height_cm = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column='Height_cm')
    volume_cm3 = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column='Volume_cm3')
    weight_kg = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column='Weight_kg')
    min_picking_qty = models.IntegerField(null=True, blank=True, db_column='MinPickingQty')

    class Meta:
        db_table = 'Products'
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'

    def __str__(self):
        return f"{self.sku} - {self.name}"


# 3. Принтеры
class Printer(models.Model):
    printer_number = models.CharField(max_length=50, db_column='PrinterNumber')

    class Meta:
        db_table = 'Printers'
        verbose_name = 'Принтер'
        verbose_name_plural = 'Принтеры'

    def __str__(self):
        return self.printer_number


# 4. Доки (Ворота приемки/отгрузки)
class Dock(models.Model):
    code = models.CharField(max_length=20, db_column='Code')
    direction = models.CharField(max_length=20, db_column='Direction') # Receiving / Shipping
    is_urgent = models.BooleanField(default=False, db_column='IsUrgent')

    class Meta:
        db_table = 'Docks'
        verbose_name = 'Док'
        verbose_name_plural = 'Доки'

    def __str__(self):
        return f"Док {self.code} ({self.direction})"


# 5. Линии доков
class DockLine(models.Model):
    dock = models.ForeignKey(Dock, on_delete=models.CASCADE, db_column='DockID', related_name='lines')
    code = models.CharField(max_length=10, db_column='Code')
    capacity = models.IntegerField(default=8, db_column='Capacity')

    class Meta:
        db_table = 'DockLines'
        verbose_name = 'Линия дока'
        verbose_name_plural = 'Линии доков'

    def __str__(self):
        return f"Линия {self.code} (Док {self.dock.code})"

    #проверка