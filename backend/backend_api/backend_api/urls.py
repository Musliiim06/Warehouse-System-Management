from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from wms.views import (
    StorageLocationViewSet, ProductViewSet, StockViewSet,
    DockViewSet, DockLineViewSet, StoreOrderViewSet,
    ReceivingScanView,
    ForkliftTaskListView, ForkliftTaskStartView, ForkliftTaskCompleteView,
    GeneratePickingTaskView, PickingTaskListView, PickingTaskTakeView,
    PickingItemConfirmView, PickingItemKorektaView,
    DockAssignPalletView, DockShipPalletView,
)

router = DefaultRouter()
router.register('storage-locations', StorageLocationViewSet)
router.register('products', ProductViewSet)
router.register('stocks', StockViewSet)
router.register('docks', DockViewSet)
router.register('dock-lines', DockLineViewSet)
router.register('orders', StoreOrderViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/receiving/scan/', ReceivingScanView.as_view(), name='receiving-scan'),
    path('api/forklift/tasks/', ForkliftTaskListView.as_view(), name='forklift-tasks'),
    path('api/forklift/tasks/<int:task_id>/start/', ForkliftTaskStartView.as_view(), name='forklift-task-start'),
    path('api/forklift/tasks/<int:task_id>/complete/', ForkliftTaskCompleteView.as_view(), name='forklift-task-complete'),
    path('api/orders/<int:order_id>/generate-picking/', GeneratePickingTaskView.as_view(), name='generate-picking'),
    path('api/picking/tasks/', PickingTaskListView.as_view(), name='picking-tasks'),
    path('api/picking/tasks/<int:task_id>/take/', PickingTaskTakeView.as_view(), name='picking-task-take'),
    path('api/picking/items/<int:item_id>/confirm/', PickingItemConfirmView.as_view(), name='picking-item-confirm'),
    path('api/picking/items/<int:item_id>/korekta/', PickingItemKorektaView.as_view(), name='picking-item-korekta'),
    path('api/shipping/docks/<str:dock_code>/assign/<int:task_id>/', DockAssignPalletView.as_view(), name='dock-assign-pallet'),
    path('api/shipping/pallets/<int:pallet_id>/ship/', DockShipPalletView.as_view(), name='dock-ship-pallet'),
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
]