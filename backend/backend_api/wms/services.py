
from django.db import transaction
from .models import StorageLocation, Stock, ForkliftTask, AuditLog

def assign_putaway_location(product):
    """
    Подбирает ячейку для размещения товара при приёмке.
    Приоритет:
    1. Ячейка на ярусе 02/03, где уже лежит этот же товар (докладка).
    2. Любая свободная (без остатков) ячейка на ярусе 02 или 03.
    """
    existing = (
        StorageLocation.objects
        .filter(shelf__in=['02', '03'], stocks__product=product)
        .distinct()
        .first()
    )
    if existing:
        return existing

    free = (
        StorageLocation.objects
        .filter(shelf__in=['02', '03'])
        .exclude(stocks__isnull=False)
        .first()
    )
    if free:
        return free

    raise ValueError('Нет свободных ячеек для размещения товара')


@transaction.atomic
def register_receiving(product, quantity):
    """
    Регистрирует приёмку: увеличивает остаток на назначенной ячейке
    и создаёт задачу погрузчику на физическое размещение.
    """
    target_location = assign_putaway_location(product)

    stock, _ = Stock.objects.get_or_create(
        product=product,
        location=target_location,
        defaults={'quantity': 0},
    )
    stock.quantity += quantity
    stock.save()

    task = ForkliftTask.objects.create(
        product=product,
        task_type=ForkliftTask.TaskType.PUTAWAY,
        source_location=None,
        target_location=target_location,
        qty=quantity,
        status=ForkliftTask.Status.NEW,
    )

    return stock, task

@transaction.atomic
def start_forklift_task(task, user):
    if task.status != ForkliftTask.Status.NEW:
        raise ValueError('Задача уже взята в работу или завершена')
    task.status = ForkliftTask.Status.IN_PROGRESS
    task.assigned_driver = user
    task.save()
    return task


@transaction.atomic
def complete_forklift_task(task):
    if task.status == ForkliftTask.Status.COMPLETED:
        raise ValueError('Задача уже завершена')

    if task.task_type in (
        ForkliftTask.TaskType.REPLENISHMENT,
        ForkliftTask.TaskType.URGENT_REPLENISHMENT,
    ):
        if not task.source_location:
            raise ValueError('У задачи пополнения не указана ячейка-источник')

        source_stock = Stock.objects.select_for_update().get(
            product=task.product, location=task.source_location
        )
        if source_stock.quantity < task.qty:
            raise ValueError('Недостаточно остатка в ячейке-источнике')
        source_stock.quantity -= task.qty
        source_stock.save()

        target_stock, _ = Stock.objects.get_or_create(
            product=task.product, location=task.target_location, defaults={'quantity': 0}
        )
        target_stock.quantity += task.qty
        target_stock.save()

    task.status = ForkliftTask.Status.COMPLETED
    task.save()
    return task


def check_and_create_replenishments():
    """
    Проверяет остатки на ярусе 01 (зона отбора) и создаёт задачи
    пополнения, если количество ниже min_picking_qty.
    """
    created = []
    picking_stocks = Stock.objects.filter(location__shelf='01').select_related('product', 'location')

    for stock in picking_stocks:
        if stock.quantity >= stock.product.min_picking_qty:
            continue

        already_pending = ForkliftTask.objects.filter(
            product=stock.product,
            target_location=stock.location,
            task_type=ForkliftTask.TaskType.REPLENISHMENT,
            status__in=[ForkliftTask.Status.NEW, ForkliftTask.Status.IN_PROGRESS],
        ).exists()
        if already_pending:
            continue

        source = (
            StorageLocation.objects
            .filter(shelf__in=['02', '03'], stocks__product=stock.product, stocks__quantity__gt=0)
            .exclude(id=stock.location_id)
            .first()
        )
        if not source:
            continue

        needed_qty = stock.product.min_picking_qty - stock.quantity
        task = ForkliftTask.objects.create(
            product=stock.product,
            task_type=ForkliftTask.TaskType.REPLENISHMENT,
            source_location=source,
            target_location=stock.location,
            qty=needed_qty,
            status=ForkliftTask.Status.NEW,
        )
        created.append(task)

    return created

from .models import (
    StoreOrder, PickingTask, PickingTaskItem, Dock, DockPallet,
)


@transaction.atomic
def create_picking_task_for_order(order):
    """
    Создаёт задачу сборки (паллету) на заказ со всеми его позициями.
    Источник для каждой позиции — ячейка яруса 01 (зона отбора) с остатком товара.
    """
    last_pallet = PickingTask.objects.filter(order=order).count()
    task = PickingTask.objects.create(
        order=order,
        status=PickingTask.Status.NEW,
        pallet_number=last_pallet + 1,
    )

    for item in order.items.all():
        source = (
            StorageLocation.objects
            .filter(shelf='01', stocks__product=item.product, stocks__quantity__gt=0)
            .first()
        )
        if not source:
            source = StorageLocation.objects.filter(shelf='01').first()

        PickingTaskItem.objects.create(
            task=task,
            product=item.product,
            source_location=source,
            qty_to_pick=item.quantity_ordered,
        )

    order.status = StoreOrder.Status.PROCESSING
    order.save()
    return task


@transaction.atomic
def take_picking_task(task, user):
    if task.status != PickingTask.Status.NEW:
        raise ValueError('Задача уже взята в работу или завершена')
    task.status = PickingTask.Status.PICKING
    task.assigned_user = user
    task.save()
    return task


@transaction.atomic
def pick_item(item, user):
    if item.status == PickingTaskItem.Status.COMPLETED:
        raise ValueError('Позиция уже собрана')

    stock = Stock.objects.select_for_update().filter(
        product=item.product, location=item.source_location
    ).first()
    if not stock or stock.quantity < item.qty_to_pick:
        raise ValueError('Недостаточно остатка в указанной ячейке')

    stock.quantity -= item.qty_to_pick
    stock.save()

    item.qty_picked = item.qty_to_pick
    item.status = PickingTaskItem.Status.COMPLETED
    item.save()

    AuditLog.objects.create(
        user=user,
        action_type=AuditLog.ActionType.PICK,
        details=f'Собрано {item.qty_to_pick} × {item.product.sku} из {item.source_location}',
    )

    _check_task_completion(item.task)
    return item


@transaction.atomic
def korekta_item(item, user):
    """Кнопка «Корректировка»: товар не найден — пропуск + срочная задача погрузчику."""
    if item.status == PickingTaskItem.Status.COMPLETED:
        raise ValueError('Позиция уже собрана')

    item.status = PickingTaskItem.Status.SKIPPED
    item.save()

    source = (
        StorageLocation.objects
        .filter(shelf__in=['02', '03'], stocks__product=item.product, stocks__quantity__gt=0)
        .first()
    )

    forklift_task = ForkliftTask.objects.create(
        product=item.product,
        task_type=ForkliftTask.TaskType.URGENT_REPLENISHMENT,
        source_location=source,
        target_location=item.source_location,
        qty=item.qty_to_pick,
        status=ForkliftTask.Status.NEW,
        is_urgent=True,
    )

    AuditLog.objects.create(
        user=user,
        action_type=AuditLog.ActionType.KOREKTA,
        details=f'Корректировка: {item.product.sku} не найден в {item.source_location}, создана срочная задача #{forklift_task.id}',
    )

    _check_task_completion(item.task)
    return item, forklift_task


def _check_task_completion(task):
    pending = task.items.filter(status=PickingTaskItem.Status.ACTIVE).exists()
    if not pending and task.status == PickingTask.Status.PICKING:
        task.status = PickingTask.Status.PRINTED
        task.save()

@transaction.atomic
def assign_pallet_to_dock(task, dock):
    """Резервирует линию дока строго по порядку A → B → C → D."""
    if task.status != PickingTask.Status.PRINTED:
        raise ValueError('Паллета ещё не готова к отгрузке (сборка не завершена)')

    line = None
    for candidate in dock.lines.order_by('code'):
        occupied = candidate.pallets.filter(
            status__in=[DockPallet.Status.RESERVED, DockPallet.Status.OCCUPIED]
        ).count()
        if occupied < candidate.capacity:
            line = candidate
            break

    if not line:
        raise ValueError('Нет свободных линий на доке')

    pallet = DockPallet.objects.create(
        dock_line=line, picking_task=task, status=DockPallet.Status.RESERVED
    )
    task.status = PickingTask.Status.DOCKED
    task.target_dock = dock
    task.save()
    return pallet


@transaction.atomic
def ship_pallet(pallet, user):
    if pallet.status == DockPallet.Status.SHIPPED:
        raise ValueError('Паллета уже отгружена')

    pallet.status = DockPallet.Status.SHIPPED
    pallet.save()

    task = pallet.picking_task
    task.status = PickingTask.Status.SHIPPED
    task.save()

    order = task.order
    if not order.picking_tasks.exclude(status=PickingTask.Status.SHIPPED).exists():
        order.status = StoreOrder.Status.COMPLETED
        order.save()

    AuditLog.objects.create(
        user=user,
        action_type=AuditLog.ActionType.SHIP,
        details=f'Отгружена паллета #{task.pallet_number} заказа #{order.id} на {pallet.dock_line}',
    )
    return pallet