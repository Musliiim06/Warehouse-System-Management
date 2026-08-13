from django.db import models
from django.contrib.auth.models import User

# ==========================================
# 1. WAREHOUSE MASTER DATA
# ==========================================

# 1. Storage Locations
class StorageLocation(models.Model):
    aisle = models.CharField(max_length=2, db_column='Aisle')
    rack = models.CharField(max_length=2, db_column='Rack')
    cell = models.CharField(max_length=1, db_column='Cell')
    shelf = models.CharField(max_length=2, db_column='Shelf')
    verification_code = models.CharField(max_length=3, db_column='VerificationCode')

    class Meta:
        db_table = 'StorageLocations'
        verbose_name = 'Storage Location'
        verbose_name_plural = 'Storage Locations'

    def __str__(self):
        return f"{self.aisle}-{self.rack}-{self.cell}-{self.shelf}"


# 2. Products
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
        verbose_name = 'Product'
        verbose_name_plural = 'Products'

    def __str__(self):
        return f"{self.sku} - {self.name}"


# 3. Printers
class Printer(models.Model):
    printer_number = models.CharField(max_length=50, db_column='PrinterNumber')

    class Meta:
        db_table = 'Printers'
        verbose_name = 'Printer'
        verbose_name_plural = 'Printers'

    def __str__(self):
        return self.printer_number


# 4. Docks
class Dock(models.Model):
    code = models.CharField(max_length=20, db_column='Code')
    direction = models.CharField(max_length=20, db_column='Direction')
    is_urgent = models.BooleanField(default=False, db_column='IsUrgent')

    class Meta:
        db_table = 'Docks'
        verbose_name = 'Dock'
        verbose_name_plural = 'Docks'

    def __str__(self):
        return f"Dock {self.code} ({self.direction})"


# 5. Dock Lines
class DockLine(models.Model):
    dock = models.ForeignKey(Dock, on_delete=models.CASCADE, db_column='DockID', related_name='lines')
    code = models.CharField(max_length=10, db_column='Code')
    capacity = models.IntegerField(default=8, db_column='Capacity')

    class Meta:
        db_table = 'DockLines'
        verbose_name = 'Dock Line'
        verbose_name_plural = 'Dock Lines'

    def __str__(self):
        return f"Line {self.code} (Dock {self.dock.code})"


# ==========================================
# 2. INVENTORY AND SHIFTS
# ==========================================

# 6. Stocks in Locations
class Stock(models.Model):
    location = models.ForeignKey(StorageLocation, on_delete=models.CASCADE, db_column='LocationID', related_name='stocks')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, db_column='ProductID', related_name='stocks')
    quantity = models.IntegerField(default=0, db_column='Quantity')

    class Meta:
        db_table = 'Stocks'
        verbose_name = 'Stock'
        verbose_name_plural = 'Stocks'


# 7. Shifts
class Shift(models.Model):
    shift_type = models.CharField(max_length=50, db_column='ShiftType')
    date = models.DateField(db_column='Date')
    duration_hours = models.DecimalField(max_digits=4, decimal_places=2, db_column='DurationHours')

    class Meta:
        db_table = 'Shifts'
        verbose_name = 'Shift'
        verbose_name_plural = 'Shifts'


# ==========================================
# 3. ORDERS AND PICKING (ORDER PICKERS)
# ==========================================

# 8. Store Orders
class StoreOrder(models.Model):
    store_number = models.IntegerField(db_column='StoreNumber')
    order_date = models.DateTimeField(auto_now_add=True, db_column='OrderDate')
    status = models.CharField(max_length=50, default='New', db_column='Status')

    class Meta:
        db_table = 'StoreOrders'
        verbose_name = 'Store Order'
        verbose_name_plural = 'Store Orders'


# 9. Store Order Items
class StoreOrderItem(models.Model):
    order = models.ForeignKey(StoreOrder, on_delete=models.CASCADE, db_column='OrderID', related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, db_column='ProductID')
    quantity_ordered = models.IntegerField(db_column='QuantityOrdered')

    class Meta:
        db_table = 'StoreOrderItems'
        verbose_name = 'Store Order Item'
        verbose_name_plural = 'Store Order Items'


# 10. Picking Tasks
class PickingTask(models.Model):
    order = models.ForeignKey(StoreOrder, on_delete=models.CASCADE, db_column='OrderID', related_name='picking_tasks')
    assigned_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, db_column='AssignedUserID')
    shift = models.ForeignKey(Shift, on_delete=models.SET_NULL, null=True, blank=True, db_column='ShiftID')
    status = models.CharField(max_length=50, default='New', db_column='Status')
    target_dock = models.ForeignKey(Dock, on_delete=models.SET_NULL, null=True, blank=True, db_column='TargetDockID')
    printer = models.ForeignKey(Printer, on_delete=models.SET_NULL, null=True, blank=True, db_column='PrinterID')
    pallet_number = models.CharField(max_length=50, null=True, blank=True, db_column='PalletNumber')

    class Meta:
        db_table = 'PickingTasks'
        verbose_name = 'Picking Task'
        verbose_name_plural = 'Picking Tasks'


# 11. Picking Task Items
class PickingTaskItem(models.Model):
    task = models.ForeignKey(PickingTask, on_delete=models.CASCADE, db_column='TaskID', related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, db_column='ProductID')
    source_location = models.ForeignKey(StorageLocation, on_delete=models.CASCADE, db_column='SourceLocationID')
    qty_to_pick = models.IntegerField(db_column='QtyToPick')
    qty_picked = models.IntegerField(default=0, db_column='QtyPicked')
    status = models.CharField(max_length=50, default='Active', db_column='Status')

    class Meta:
        db_table = 'PickingTaskItems'
        verbose_name = 'Picking Task Item'
        verbose_name_plural = 'Picking Task Items'


# 12. Dock Pallets
class DockPallet(models.Model):
    dock_line = models.ForeignKey(DockLine, on_delete=models.CASCADE, db_column='DockLineID', related_name='pallets')
    picking_task = models.ForeignKey(PickingTask, on_delete=models.CASCADE, db_column='PickingTaskID')
    status = models.CharField(max_length=50, default='Reserved', db_column='Status')
    assigned_at = models.DateTimeField(auto_now_add=True, db_column='AssignedAt')

    class Meta:
        db_table = 'DockPallets'
        verbose_name = 'Dock Pallet'
        verbose_name_plural = 'Dock Pallets'


# ==========================================
# 4. HIGH-BAY WAREHOUSE (FORKLIFTS) AND AUDIT
# ==========================================

# 13. Forklift Tasks (Putaway, Replenishment, Korekta)
class ForkliftTask(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, db_column='ProductID')
    task_type = models.CharField(max_length=50, db_column='TaskType')
    source_location = models.ForeignKey(StorageLocation, on_delete=models.CASCADE, db_column='SourceLocationID', related_name='forklift_source_tasks')
    target_location = models.ForeignKey(StorageLocation, on_delete=models.CASCADE, db_column='TargetLocationID', related_name='forklift_target_tasks')
    assigned_driver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, db_column='AssignedDriverID')
    status = models.CharField(max_length=50, default='New', db_column='Status')
    qty = models.IntegerField(db_column='Qty')
    is_urgent = models.BooleanField(default=False, db_column='IsUrgent')
    created_at = models.DateTimeField(auto_now_add=True, db_column='CreatedAt')

    class Meta:
        db_table = 'ForkliftTasks'
        verbose_name = 'Forklift Task'
        verbose_name_plural = 'Forklift Tasks'


# 14. Audit Log
class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, db_column='UserID')
    action_type = models.CharField(max_length=50, db_column='ActionType')
    details = models.TextField(null=True, blank=True, db_column='Details')
    timestamp = models.DateTimeField(auto_now_add=True, db_column='Timestamp')

    class Meta:
        db_table = 'AuditLogs'
        verbose_name = 'Audit Log'
        verbose_name_plural = 'Audit Logs'