from django.shortcuts import render

# Create your views here.
from django.db.models import Count, F
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Category, Supplier, Product, StockTransaction
from .serializers import (
    CategorySerializer,
    SupplierSerializer,
    ProductReadSerializer,
    ProductWriteSerializer,
    StockTransactionSerializer,
)
from .filters import ProductFilter, StockTransactionFilter


class CategoryViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class   = CategorySerializer
    filter_backends    = [SearchFilter, OrderingFilter]
    search_fields      = ['name', 'description']
    ordering_fields    = ['name', 'created_at']
    ordering           = ['name']

    def get_queryset(self):
        # Annotate with product count so serializer can include it
        return Category.objects.annotate(product_count=Count('products'))


class SupplierViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class   = SupplierSerializer
    filter_backends    = [SearchFilter, OrderingFilter, DjangoFilterBackend]
    search_fields      = ['name', 'contact_name', 'email']
    ordering_fields    = ['name', 'created_at']
    filterset_fields   = ['is_active']
    ordering           = ['name']

    def get_queryset(self):
        return Supplier.objects.annotate(product_count=Count('products'))


class ProductViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filter_backends    = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class    = ProductFilter
    search_fields      = ['name', 'sku', 'description']
    ordering_fields    = ['name', 'sku', 'unit_price', 'quantity_in_stock', 'created_at']
    ordering           = ['name']

    def get_queryset(self):
        return Product.objects.select_related('category', 'supplier').all()

    def get_serializer_class(self):
        """Use different serializers for reads vs writes."""
        if self.action in ['list', 'retrieve']:
            return ProductReadSerializer
        return ProductWriteSerializer

    @action(detail=False, methods=['get'], url_path='low-stock')
    def low_stock(self, request):
        """
        GET /api/products/low-stock/
        Returns all products at or below their restock threshold.
        """
        qs = self.get_queryset().filter(
            quantity_in_stock__lte=F('low_stock_threshold'),
            is_active=True,
        )
        serializer = ProductReadSerializer(qs, many=True, context={'request': request})
        return Response({
            'count': qs.count(),
            'results': serializer.data,
        })

    @action(detail=False, methods=['get'], url_path='summary')
    def summary(self, request):
        """
        GET /api/products/summary/
        Dashboard-ready stats snapshot.
        """
        qs = Product.objects.filter(is_active=True)
        total_products   = qs.count()
        low_stock_count  = qs.filter(quantity_in_stock__lte=F('low_stock_threshold')).count()
        out_of_stock     = qs.filter(quantity_in_stock=0).count()
        total_stock_value = sum(
            p.unit_price * p.quantity_in_stock
            for p in qs.only('unit_price', 'quantity_in_stock')
        )
        return Response({
            'total_products':    total_products,
            'low_stock_count':   low_stock_count,
            'out_of_stock':      out_of_stock,
            'total_stock_value': round(total_stock_value, 2),
        })


class StockTransactionViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class   = StockTransactionSerializer
    filter_backends    = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class    = StockTransactionFilter
    search_fields      = ['product__name', 'product__sku', 'reference_number', 'notes']
    ordering_fields    = ['created_at', 'quantity']
    ordering           = ['-created_at']
    http_method_names  = ['get', 'post', 'head', 'options']  # No PUT/PATCH/DELETE

    def get_queryset(self):
        return StockTransaction.objects.select_related(
            'product', 'created_by'
        ).all()