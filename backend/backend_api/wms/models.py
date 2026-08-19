from django.db import models
from django.contrib.auth.models import User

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

class Employee(models.Model):
    class Role(models.TextChoices):
        DOCKER = "docker", "Докер"
        FORKLIFT = "forklift", "Водитель погрузчика"
        PICKER = "picker", "Комплектовщик"
        MANAGER = "manager", "Менеджер"

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=Role.choices)

    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})" 


class Product(models.Model):
    sku = models.CharField(max_length=50, unique=True, db_column='SKU')
    name = models.CharField(max_length=255, db_column='Name')
    length_cm = models.DecimalField(max_digits=6, decimal_places=2, db_column='Length_cm')
    width_cm = models.DecimalField(max_digits=6, decimal_places=2, db_column='Width_cm')
    height_cm = models.DecimalField(max_digits=6, decimal_places=2, db_column='Height_cm')
    volume_cm3 = models.DecimalField(max_digits=10, decimal_places=2, db_column='Volume_cm3')
    weight_kg = models.DecimalField(max_digits=6, decimal_places=2, db_column='Weight_kg')
    min_picking_qty = models.PositiveIntegerField(db_column='MinPickingQty')

    class Meta:
        db_table = 'Products'
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'

    def __str__(self):
        return f"{self.sku} — {self.name}"


class Stock(models.Model):
    location = models.ForeignKey(StorageLocation, on_delete=models.CASCADE, db_column='LocationID', related_name='stocks')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, db_column='ProductID', related_name='stocks')
    quantity = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'Stocks'
        verbose_name = 'Остаток'
        verbose_name_plural = 'Остатки'

    def __str__(self):
        return f"{self.product.sku} × {self.quantity} @ {self.location}" 

class Printer(models.Model):
    printer_number = models.CharField(max_length=20, unique=True, db_column='PrinterNumber')

    class Meta:
        db_table = 'Printers'
        verbose_name = 'Принтер'
        verbose_name_plural = 'Принтеры'

    def __str__(self):
        return self.printer_number


class Dock(models.Model):
    class Direction(models.TextChoices):
        RECEIVING = 'Receiving', 'Приёмка'
        SHIPPING = 'Shipping', 'Отгрузка'

    code = models.CharField(max_length=10, unique=True, db_column='Code')
    direction = models.CharField(max_length=20, choices=Direction.choices, db_column='Direction')
    is_urgent = models.BooleanField(default=False, db_column='IsUrgent')

    class Meta:
        db_table = 'Docks'
        verbose_name = 'Док'
        verbose_name_plural = 'Доки'

    def __str__(self):
        return self.code


class DockLine(models.Model):
    dock = models.ForeignKey(Dock, on_delete=models.CASCADE, db_column='DockID', related_name='lines')
    code = models.CharField(max_length=1, db_column='Code')  # A/B/C/D
    capacity = models.PositiveIntegerField(default=8, db_column='Capacity')

    class Meta:
        db_table = 'DockLines'
        verbose_name = 'Линия дока'
        verbose_name_plural = 'Линии доков'

    def __str__(self):
        return f"{self.dock.code}-{self.code}"


class DockPallet(models.Model):
    class Status(models.TextChoices):
        RESERVED = 'Reserved', 'Зарезервировано'
        OCCUPIED = 'Occupied', 'Занято'
        SHIPPED = 'Shipped', 'Отгружено'

    dock_line = models.ForeignKey(DockLine, on_delete=models.CASCADE, related_name='pallets')
    picking_task = models.ForeignKey('PickingTask', on_delete=models.CASCADE, related_name='dock_pallets', null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RESERVED)
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'DockPallets'
        verbose_name = 'Паллета на доке'
        verbose_name_plural = 'Паллеты на доках'

    def __str__(self):
        return f"{self.dock_line} — {self.status}"     


class Shift(models.Model):
    shift_type = models.CharField(max_length=50)
    date = models.DateField()
    duration_hours = models.PositiveSmallIntegerField()

    class Meta:
        db_table = 'Shifts'
        verbose_name = 'Смена'
        verbose_name_plural = 'Смены'

    def __str__(self):
        return f"{self.date} ({self.shift_type})"


class StoreOrder(models.Model):
    class Status(models.TextChoices):
        NEW = 'New', 'Новый'
        PROCESSING = 'Processing', 'В обработке'
        COMPLETED = 'Completed', 'Завершён'

    store_number = models.PositiveSmallIntegerField()
    order_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)

    class Meta:
        db_table = 'StoreOrders'
        verbose_name = 'Заказ магазина'
        verbose_name_plural = 'Заказы магазинов'

    def __str__(self):
        return f"Заказ #{self.id} — Магазин {self.store_number}"


class StoreOrderItem(models.Model):
    order = models.ForeignKey(StoreOrder, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity_ordered = models.PositiveIntegerField()

    class Meta:
        db_table = 'StoreOrderItems'
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказов'

    def __str__(self):
        return f"{self.product.sku} × {self.quantity_ordered}"  

class PickingTask(models.Model):
    class Status(models.TextChoices):
        NEW = 'New', 'Новая'
        PICKING = 'Picking', 'Сборка'
        PRINTED = 'Printed', 'Этикетка напечатана'
        DOCKED = 'Docked', 'На доке'
        SHIPPED = 'Shipped', 'Отгружено'

    order = models.ForeignKey(StoreOrder, on_delete=models.CASCADE, related_name='picking_tasks')
    assigned_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='picking_tasks')
    shift = models.ForeignKey(Shift, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    target_dock = models.ForeignKey(Dock, on_delete=models.SET_NULL, null=True, blank=True)
    printer = models.ForeignKey(Printer, on_delete=models.SET_NULL, null=True, blank=True)
    pallet_number = models.PositiveIntegerField()

    class Meta:
        db_table = 'PickingTasks'
        verbose_name = 'Задача сборки'
        verbose_name_plural = 'Задачи сборки'

    def __str__(self):
        return f"Паллета #{self.pallet_number} ({self.status})"


class PickingTaskItem(models.Model):
    class Status(models.TextChoices):
        ACTIVE = 'Active', 'Активно'
        SKIPPED = 'SkippedForKorekta', 'Пропущено (корректировка)'
        COMPLETED = 'Completed', 'Собрано'

    task = models.ForeignKey(PickingTask, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    source_location = models.ForeignKey(StorageLocation, on_delete=models.CASCADE)
    qty_to_pick = models.PositiveIntegerField()
    qty_picked = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        db_table = 'PickingTaskItems'
        verbose_name = 'Позиция сборки'
        verbose_name_plural = 'Позиции сборки'

    def __str__(self):
        return f"{self.product.sku} ({self.status})"


class ForkliftTask(models.Model):
    class TaskType(models.TextChoices):
        PUTAWAY = 'Putaway', 'Размещение'
        REPLENISHMENT = 'Replenishment', 'Пополнение'
        URGENT_REPLENISHMENT = 'UrgentReplenishment', 'Срочное пополнение'

    class Status(models.TextChoices):
        NEW = 'New', 'Новая'
        IN_PROGRESS = 'InProgress', 'В процессе'
        COMPLETED = 'Completed', 'Завершена'

    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    task_type = models.CharField(max_length=30, choices=TaskType.choices)
    source_location = models.ForeignKey(StorageLocation, on_delete=models.SET_NULL, null=True, blank=True, related_name='forklift_sources')
    target_location = models.ForeignKey(StorageLocation, on_delete=models.SET_NULL, null=True, blank=True, related_name='forklift_targets')
    assigned_driver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='forklift_tasks')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    qty = models.PositiveIntegerField()
    is_urgent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ForkliftTasks'
        verbose_name = 'Задача погрузчика'
        verbose_name_plural = 'Задачи погрузчика'

    def __str__(self):
        return f"{self.get_task_type_display()} — {self.product.sku}"


class AuditLog(models.Model):
    class ActionType(models.TextChoices):
        PICK = 'Pick', 'Сборка'
        MOVE = 'Move', 'Перемещение'
        REPLENISH = 'Replenish', 'Пополнение'
        KOREKTA = 'Korekta', 'Корректировка'
        SHIP = 'Ship', 'Отгрузка'

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action_type = models.CharField(max_length=20, choices=ActionType.choices)
    details = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'AuditLogs'
        verbose_name = 'Запись журнала'
        verbose_name_plural = 'Журнал операций'

    def __str__(self):
        return f"{self.timestamp} — {self.get_action_type_display()}"  