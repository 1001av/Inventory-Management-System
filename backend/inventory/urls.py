from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CategoryViewSet,
    SupplierViewSet,
    ProductViewSet,
    StockTransactionViewSet,
)

router = DefaultRouter()
router.register(r'categories',    CategoryViewSet,        basename='category')
router.register(r'suppliers',     SupplierViewSet,        basename='supplier')
router.register(r'products',      ProductViewSet,         basename='product')
router.register(r'transactions',  StockTransactionViewSet, basename='transaction')

urlpatterns = [
    path('', include(router.urls)),
]