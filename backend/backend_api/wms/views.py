from .models import StoreOrder, PickingTask, PickingTaskItem, DockPallet
from .permissions import IsPicker, IsManager
from rest_framework import viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.db.models import Q

from .models import (
    StorageLocation, Product, Stock, Dock, DockLine, StoreOrder,
    ForkliftTask, AuditLog,
)
from .serializers import (
    StorageLocationSerializer, ProductSerializer, StockSerializer,
    DockSerializer, DockLineSerializer, StoreOrderSerializer,
)
from .permissions import IsDocker, IsForklift
from . import services


class StorageLocationViewSet(viewsets.ModelViewSet):
    queryset = StorageLocation.objects.all()
    serializer_class = StorageLocationSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class StockViewSet(viewsets.ModelViewSet):
    queryset = Stock.objects.select_related('product', 'location').all()
    serializer_class = StockSerializer


class DockViewSet(viewsets.ModelViewSet):
    queryset = Dock.objects.prefetch_related('lines').all()
    serializer_class = DockSerializer


class DockLineViewSet(viewsets.ModelViewSet):
    queryset = DockLine.objects.select_related('dock').all()
    serializer_class = DockLineSerializer


class StoreOrderViewSet(viewsets.ModelViewSet):
    queryset = StoreOrder.objects.prefetch_related('items').all()
    serializer_class = StoreOrderSerializer


class ReceivingScanView(APIView):
    permission_classes = [IsDocker]

    def post(self, request):
        dock_code = request.data.get('dock_code')
        sku = request.data.get('sku')
        quantity = request.data.get('quantity')

        if not all([dock_code, sku, quantity]):
            return Response(
                {'detail': 'dock_code, sku и quantity обязательны'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            quantity = int(quantity)
            if quantity <= 0:
                raise ValueError
        except (TypeError, ValueError):
            return Response(
                {'detail': 'quantity должно быть положительным числом'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        dock = get_object_or_404(Dock, code=dock_code, direction=Dock.Direction.RECEIVING)
        product = get_object_or_404(Product, sku=sku)

        try:
            stock, task = services.register_receiving(product, quantity)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_409_CONFLICT)

        AuditLog.objects.create(
            user=request.user,
            action_type=AuditLog.ActionType.MOVE,
            details=(
                f'Приёмка {quantity} × {product.sku} на {dock.code}, '
                f'назначена ячейка {task.target_location}, ForkliftTask #{task.id}'
            ),
        )

        return Response({
            'stock_id': stock.id,
            'location': str(task.target_location),
            'forklift_task_id': task.id,
            'quantity_total': stock.quantity,
        }, status=status.HTTP_201_CREATED)


class ForkliftTaskListView(APIView):
    permission_classes = [IsForklift]

    def get(self, request):
        tasks = ForkliftTask.objects.filter(
            Q(status=ForkliftTask.Status.NEW) |
            Q(status=ForkliftTask.Status.IN_PROGRESS, assigned_driver=request.user)
        ).order_by('-is_urgent', 'created_at')

        data = [
            {
                'id': t.id,
                'task_type': t.task_type,
                'product_sku': t.product.sku,
                'source_location': str(t.source_location) if t.source_location else None,
                'target_location': str(t.target_location),
                'qty': t.qty,
                'status': t.status,
                'is_urgent': t.is_urgent,
            }
            for t in tasks
        ]
        return Response(data)


class ForkliftTaskStartView(APIView):
    permission_classes = [IsForklift]

    def post(self, request, task_id):
        task = get_object_or_404(ForkliftTask, id=task_id)
        try:
            services.start_forklift_task(task, request.user)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_409_CONFLICT)
        return Response({'id': task.id, 'status': task.status})


class ForkliftTaskCompleteView(APIView):
    permission_classes = [IsForklift]

    def post(self, request, task_id):
        task = get_object_or_404(ForkliftTask, id=task_id, assigned_driver=request.user)
        try:
            services.complete_forklift_task(task)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_409_CONFLICT)

        AuditLog.objects.create(
            user=request.user,
            action_type=AuditLog.ActionType.MOVE,
            details=f'Погрузчик завершил задачу #{task.id} ({task.task_type}) для {task.product.sku}',
        )
        return Response({'id': task.id, 'status': task.status})
    
class GeneratePickingTaskView(APIView):
    """Создаёт задачу сборки для заказа (вызывает менеджер)."""
    permission_classes = [IsManager]

    def post(self, request, order_id):
        order = get_object_or_404(StoreOrder, id=order_id)
        task = services.create_picking_task_for_order(order)
        return Response({'task_id': task.id, 'pallet_number': task.pallet_number}, status=status.HTTP_201_CREATED)


class PickingTaskListView(APIView):
    permission_classes = [IsPicker]

    def get(self, request):
        tasks = PickingTask.objects.filter(
            Q(status=PickingTask.Status.NEW) |
            Q(status=PickingTask.Status.PICKING, assigned_user=request.user)
        ).order_by('id')

        data = [
            {
                'id': t.id,
                'order_id': t.order_id,
                'pallet_number': t.pallet_number,
                'status': t.status,
                'items': [
                    {
                        'id': i.id,
                        'product_sku': i.product.sku,
                        'source_location': str(i.source_location),
                        'qty_to_pick': i.qty_to_pick,
                        'status': i.status,
                    }
                    for i in t.items.all()
                ],
            }
            for t in tasks
        ]
        return Response(data)


class PickingTaskTakeView(APIView):
    permission_classes = [IsPicker]

    def post(self, request, task_id):
        task = get_object_or_404(PickingTask, id=task_id)
        try:
            services.take_picking_task(task, request.user)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_409_CONFLICT)
        return Response({'id': task.id, 'status': task.status})


class PickingItemConfirmView(APIView):
    permission_classes = [IsPicker]

    def post(self, request, item_id):
        item = get_object_or_404(PickingTaskItem, id=item_id, task__assigned_user=request.user)
        try:
            services.pick_item(item, request.user)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_409_CONFLICT)
        return Response({'id': item.id, 'status': item.status})


class PickingItemKorektaView(APIView):
    permission_classes = [IsPicker]

    def post(self, request, item_id):
        item = get_object_or_404(PickingTaskItem, id=item_id, task__assigned_user=request.user)
        try:
            _, forklift_task = services.korekta_item(item, request.user)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_409_CONFLICT)
        return Response({'id': item.id, 'status': item.status, 'forklift_task_id': forklift_task.id})

class DockAssignPalletView(APIView):
    permission_classes = [IsDocker]

    def post(self, request, dock_code, task_id):
        dock = get_object_or_404(Dock, code=dock_code, direction=Dock.Direction.SHIPPING)
        task = get_object_or_404(PickingTask, id=task_id)
        try:
            pallet = services.assign_pallet_to_dock(task, dock)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_409_CONFLICT)
        return Response({'pallet_id': pallet.id, 'line': str(pallet.dock_line), 'status': pallet.status})


class DockShipPalletView(APIView):
    permission_classes = [IsDocker]

    def post(self, request, pallet_id):
        pallet = get_object_or_404(DockPallet, id=pallet_id)
        try:
            services.ship_pallet(pallet, request.user)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_409_CONFLICT)
        return Response({'pallet_id': pallet.id, 'status': pallet.status})