from rest_framework import serializers
from .models import (
    StorageLocation, Employee, Product, Stock, Printer, Dock, DockLine,
    DockPallet, Shift, StoreOrder, StoreOrderItem,
    PickingTask, PickingTaskItem, ForkliftTask, AuditLog,
)


class StorageLocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = StorageLocation
        fields = '__all__'


class EmployeeSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Employee
        fields = ['id', 'user', 'username', 'role']


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'


class StockSerializer(serializers.ModelSerializer):
    product_sku = serializers.CharField(source='product.sku', read_only=True)
    location_address = serializers.SerializerMethodField()

    class Meta:
        model = Stock
        fields = ['id', 'location', 'location_address', 'product', 'product_sku', 'quantity']

    def get_location_address(self, obj):
        return str(obj.location)


class PrinterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Printer
        fields = '__all__'


class DockLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = DockLine
        fields = '__all__'


class DockSerializer(serializers.ModelSerializer):
    lines = DockLineSerializer(many=True, read_only=True)

    class Meta:
        model = Dock
        fields = ['id', 'code', 'direction', 'is_urgent', 'lines']


class DockPalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = DockPallet
        fields = '__all__'


class ShiftSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shift
        fields = '__all__'


class StoreOrderItemSerializer(serializers.ModelSerializer):
    product_sku = serializers.CharField(source='product.sku', read_only=True)

    class Meta:
        model = StoreOrderItem
        fields = ['id', 'order', 'product', 'product_sku', 'quantity_ordered']


class StoreOrderSerializer(serializers.ModelSerializer):
    items = StoreOrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = StoreOrder
        fields = ['id', 'store_number', 'order_date', 'status', 'items']


class PickingTaskItemSerializer(serializers.ModelSerializer):
    product_sku = serializers.CharField(source='product.sku', read_only=True)
    source_location_address = serializers.SerializerMethodField()

    class Meta:
        model = PickingTaskItem
        fields = ['id', 'task', 'product', 'product_sku', 'source_location',
                   'source_location_address', 'qty_to_pick', 'qty_picked', 'status']

    def get_source_location_address(self, obj):
        return str(obj.source_location)


class PickingTaskSerializer(serializers.ModelSerializer):
    items = PickingTaskItemSerializer(many=True, read_only=True)
    assigned_user_name = serializers.CharField(source='assigned_user.username', read_only=True)

    class Meta:
        model = PickingTask
        fields = ['id', 'order', 'assigned_user', 'assigned_user_name', 'shift',
                   'status', 'target_dock', 'printer', 'pallet_number', 'items']


class ForkliftTaskSerializer(serializers.ModelSerializer):
    product_sku = serializers.CharField(source='product.sku', read_only=True)
    assigned_driver_name = serializers.CharField(source='assigned_driver.username', read_only=True)

    class Meta:
        model = ForkliftTask
        fields = ['id', 'product', 'product_sku', 'task_type', 'source_location',
                   'target_location', 'assigned_driver', 'assigned_driver_name',
                   'status', 'qty', 'is_urgent', 'created_at']


class AuditLogSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True, default=None)

    class Meta:
        model = AuditLog
        fields = ['id', 'user', 'username', 'action_type', 'details', 'timestamp']