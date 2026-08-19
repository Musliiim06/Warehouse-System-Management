from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from .models import (
    Product, Stock, Printer, Dock, DockLine, DockPallet,
    Shift, StoreOrder, StoreOrderItem,
    PickingTask, PickingTaskItem, ForkliftTask, AuditLog,
) 

from .models import StorageLocation, Employee


@admin.register(StorageLocation)
class StorageLocationAdmin(admin.ModelAdmin):
    list_display = ("aisle", "rack", "cell", "shelf")


class EmployeeInline(admin.StackedInline):
    model = Employee
    can_delete = False
    verbose_name_plural = "Роль сотрудника"


class CustomUserAdmin(UserAdmin):
    inlines = (EmployeeInline,)


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
admin.site.register(Product)
admin.site.register(Stock)
admin.site.register(Printer)
admin.site.register(Dock)
admin.site.register(DockLine)
admin.site.register(DockPallet)
admin.site.register(Shift)
admin.site.register(StoreOrder)
admin.site.register(StoreOrderItem)
admin.site.register(PickingTask)
admin.site.register(PickingTaskItem)
admin.site.register(ForkliftTask)
admin.site.register(AuditLog)