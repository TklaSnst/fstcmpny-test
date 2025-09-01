from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    StatusViewSet, TransactionTypeViewSet, CategoryViewSet,
    SubcategoryViewSet, CashFlowViewSet
)
from .web_views import (
    dashboard, cash_flow_list, cash_flow_create, cash_flow_edit,
    cash_flow_delete, statistics, get_subcategories
)

router = DefaultRouter()
router.register(r'statuses', StatusViewSet)
router.register(r'transaction-types', TransactionTypeViewSet)
router.register(r'categories', CategoryViewSet)
router.register(r'subcategories', SubcategoryViewSet)
router.register(r'cash-flows', CashFlowViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
    
    path('', dashboard, name='dashboard'),
    path('transactions/', cash_flow_list, name='cash_flow_list'),
    path('transactions/create/', cash_flow_create, name='cash_flow_create'),
    path('transactions/<int:pk>/edit/', cash_flow_edit, name='cash_flow_edit'),
    path('transactions/<int:pk>/delete/', cash_flow_delete, name='cash_flow_delete'),
    path('statistics/', statistics, name='statistics'),
    path('get-subcategories/', get_subcategories, name='get_subcategories'),
]
