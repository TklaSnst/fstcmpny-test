from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum
from django.http import JsonResponse
from datetime import datetime, timedelta
from .models import CashFlow, Status, TransactionType, Category, Subcategory
from .forms import CashFlowForm


def dashboard(request):
    today = datetime.now().date()
    start_of_month = today.replace(day=1)
    
    current_month_income = CashFlow.objects.filter(
        date__gte=start_of_month,
        transaction_type__name='Пополнение'
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    current_month_expense = CashFlow.objects.filter(
        date__gte=start_of_month,
        transaction_type__name='Списание'
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    current_month_balance = current_month_income - current_month_expense
    
    recent_transactions = CashFlow.objects.select_related(
        'status', 'transaction_type', 'category', 'subcategory'
    ).order_by('-date', '-created_at')[:10]
    
    category_stats = CashFlow.objects.filter(
        date__gte=start_of_month
    ).values('category__name').annotate(
        total=Sum('amount')
    ).order_by('-total')[:5]
    
    context = {
        'current_month_income': current_month_income,
        'current_month_expense': current_month_expense,
        'current_month_balance': current_month_balance,
        'recent_transactions': recent_transactions,
        'category_stats': category_stats,
    }
    
    return render(request, 'cash_flow/dashboard.html', context)


def cash_flow_list(request):
    transactions = CashFlow.objects.select_related(
        'status', 'transaction_type', 'category', 'subcategory'
    ).order_by('-date', '-created_at')
    
    status_filter = request.GET.get('status')
    if status_filter:
        transactions = transactions.filter(status_id=status_filter)
    
    type_filter = request.GET.get('type')
    if type_filter:
        transactions = transactions.filter(transaction_type_id=type_filter)
    
    category_filter = request.GET.get('category')
    if category_filter:
        transactions = transactions.filter(category_id=category_filter)
    
    search = request.GET.get('search')
    if search:
        transactions = transactions.filter(comment__icontains=search)
    
    statuses = Status.objects.all()
    transaction_types = TransactionType.objects.all()
    categories = Category.objects.all()
    
    context = {
        'transactions': transactions,
        'statuses': statuses,
        'transaction_types': transaction_types,
        'categories': categories,
    }
    
    return render(request, 'cash_flow/cash_flow_list.html', context)


def cash_flow_create(request):
    if request.method == 'POST':
        form = CashFlowForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Транзакция успешно создана!')
            return redirect('cash_flow_list')
    else:
        form = CashFlowForm()
    
    context = {
        'form': form,
        'title': 'Новая транзакция',
    }
    
    return render(request, 'cash_flow/cash_flow_form.html', context)


def cash_flow_edit(request, pk):
    transaction = get_object_or_404(CashFlow, pk=pk)
    
    if request.method == 'POST':
        form = CashFlowForm(request.POST, instance=transaction)
        if form.is_valid():
            form.save()
            messages.success(request, 'Транзакция успешно обновлена!')
            return redirect('cash_flow_list')
    else:
        form = CashFlowForm(instance=transaction)
    
    context = {
        'form': form,
        'transaction': transaction,
        'title': 'Редактирование транзакции',
    }
    
    return render(request, 'cash_flow/cash_flow_form.html', context)


def cash_flow_delete(request, pk):
    transaction = get_object_or_404(CashFlow, pk=pk)
    
    if request.method == 'POST':
        transaction.delete()
        messages.success(request, 'Транзакция успешно удалена!')
        return redirect('cash_flow_list')
    
    context = {
        'transaction': transaction,
    }
    
    return render(request, 'cash_flow/cash_flow_confirm_delete.html', context)


def statistics(request):
    months_data = []
    for i in range(6):
        date = datetime.now().date() - timedelta(days=30*i)
        start_of_month = date.replace(day=1)
        if date.month == 12:
            end_of_month = date.replace(year=date.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            end_of_month = date.replace(month=date.month + 1, day=1) - timedelta(days=1)
        
        income = CashFlow.objects.filter(
            date__range=[start_of_month, end_of_month],
            transaction_type__name='Пополнение'
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        expense = CashFlow.objects.filter(
            date__range=[start_of_month, end_of_month],
            transaction_type__name='Списание'
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        months_data.append({
            'month': start_of_month.strftime('%B %Y'),
            'income': float(income),
            'expense': float(expense),
            'balance': float(income - expense),
        })
    
    category_stats = CashFlow.objects.values('category__name').annotate(
        total=Sum('amount')
    ).order_by('-total')
    
    status_stats = CashFlow.objects.values('status__name').annotate(
        total=Sum('amount')
    ).order_by('-total')
    
    context = {
        'months_data': months_data,
        'category_stats': category_stats,
        'status_stats': status_stats,
    }
    
    return render(request, 'cash_flow/statistics.html', context)


def get_subcategories(request):
    category_id = request.GET.get('category_id')
    if category_id:
        subcategories = Subcategory.objects.filter(category_id=category_id)
        data = [{'id': sub.id, 'name': sub.name} for sub in subcategories]
        return JsonResponse(data, safe=False)
    return JsonResponse([], safe=False)
