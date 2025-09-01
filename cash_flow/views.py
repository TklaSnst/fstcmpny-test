from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters import rest_framework as filters
from django.db.models import Sum, Q
from datetime import datetime, timedelta
from .models import Status, TransactionType, Category, Subcategory, CashFlow
from .serializers import (
    StatusSerializer, TransactionTypeSerializer, CategorySerializer,
    SubcategorySerializer, CashFlowSerializer, CashFlowCreateSerializer
)


class StatusViewSet(viewsets.ModelViewSet):
    queryset = Status.objects.all()
    serializer_class = StatusSerializer


class TransactionTypeViewSet(viewsets.ModelViewSet):
    queryset = TransactionType.objects.all()
    serializer_class = TransactionTypeSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class SubcategoryViewSet(viewsets.ModelViewSet):
    queryset = Subcategory.objects.all()
    serializer_class = SubcategorySerializer
    
    def get_queryset(self):
        queryset = Subcategory.objects.all()
        category_id = self.request.query_params.get('category', None)
        if category_id is not None:
            queryset = queryset.filter(category_id=category_id)
        return queryset


class CashFlowFilter(filters.FilterSet):
    date_from = filters.DateFilter(field_name='date', lookup_expr='gte')
    date_to = filters.DateFilter(field_name='date', lookup_expr='lte')
    amount_min = filters.NumberFilter(field_name='amount', lookup_expr='gte')
    amount_max = filters.NumberFilter(field_name='amount', lookup_expr='lte')
    
    class Meta:
        model = CashFlow
        fields = {
            'status': ['exact'],
            'transaction_type': ['exact'],
            'category': ['exact'],
            'subcategory': ['exact'],
        }


class CashFlowViewSet(viewsets.ModelViewSet):
    queryset = CashFlow.objects.all()
    serializer_class = CashFlowSerializer
    filterset_class = CashFlowFilter
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CashFlowCreateSerializer
        return CashFlowSerializer
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        date_from = request.query_params.get('date_from')
        date_to = request.query_params.get('date_to')
        status = request.query_params.get('status')
        category = request.query_params.get('category')
        
        queryset = self.get_queryset()
        
        if date_from:
            queryset = queryset.filter(date__gte=date_from)
        if date_to:
            queryset = queryset.filter(date__lte=date_to)
        if status:
            queryset = queryset.filter(status_id=status)
        if category:
            queryset = queryset.filter(category_id=category)
        
        total_income = queryset.filter(
            transaction_type__name__in=['Пополнение']
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        total_expense = queryset.filter(
            transaction_type__name__in=['Списание']
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        balance = total_income - total_expense
        
        category_stats = queryset.values('category__name').annotate(
            total=Sum('amount')
        ).order_by('-total')
        
        status_stats = queryset.values('status__name').annotate(
            total=Sum('amount')
        ).order_by('-total')
        
        return Response({
            'total_income': float(total_income),
            'total_expense': float(total_expense),
            'balance': float(balance),
            'category_statistics': list(category_stats),
            'status_statistics': list(status_stats),
            'total_transactions': queryset.count(),
        })
    
    @action(detail=False, methods=['get'])
    def monthly_report(self, request):
        year = int(request.query_params.get('year', datetime.now().year))
        month = int(request.query_params.get('month', datetime.now().month))
        
        start_date = datetime(year, month, 1).date()
        if month == 12:
            end_date = datetime(year + 1, 1, 1).date() - timedelta(days=1)
        else:
            end_date = datetime(year, month + 1, 1).date() - timedelta(days=1)
        
        queryset = self.get_queryset().filter(date__range=[start_date, end_date])
        
        income = queryset.filter(
            transaction_type__name__in=['Пополнение']
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        expense = queryset.filter(
            transaction_type__name__in=['Списание']
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        return Response({
            'year': year,
            'month': month,
            'income': float(income),
            'expense': float(expense),
            'balance': float(income - expense),
            'transactions_count': queryset.count(),
        })
