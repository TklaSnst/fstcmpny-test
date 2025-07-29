from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import render
from .models import CashFlow
from .serializers import CashFlowSerializer
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse, HttpResponseRedirect

@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def transactions_root(request):
    if request.method == 'GET':
        return render(request, 'transactions/cashflow.html')
    elif request.method == 'POST':
        if not request.user or not request.user.is_authenticated:
            return Response({'detail': 'Authentication credentials were not provided.'}, status=401)
        try:
            offset = int(request.query_params.get('offset', 0))
        except (ValueError, TypeError):
            offset = 0
        if offset < 0:
            offset = 0
        queryset = CashFlow.objects.filter(user=request.user).order_by('-date')
        total = queryset.count()
        if offset >= total and total > 0:
            return JsonResponse({'redirect': '/transactions/?offset=0'})
        page = queryset[offset:offset+10]
        serializer = CashFlowSerializer(page, many=True)
        return Response({'results': serializer.data, 'total': total, 'offset': offset})


@api_view(['GET'])
@permission_classes([AllowAny])
def cashflow_add_page(request):
    return render(request, 'transactions/add_cashflow.html')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cashflow_add(request):
    if not request.user or not request.user.is_authenticated:
        return Response({'detail': 'Authentication credentials were not provided.'}, status=401)
    data = request.data.copy()
    data['user'] = request.user.id
    serializer = CashFlowSerializer(data=data)
    if serializer.is_valid():
        serializer.save(user=request.user)
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def cashflow_delete(request, id):
    try:
        cashflow = CashFlow.objects.get(id=id, user=request.user)
        cashflow.delete()
        return Response({'status': 'deleted'})
    except CashFlow.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)


@api_view(['GET', 'PUT'])
def cashflow_edit(request, id):
    if request.method == 'GET':
        return render(request, 'transactions/edit_cashflow.html')
    elif request.method == 'PUT':
        if not request.user or not request.user.is_authenticated:
            return Response({'detail': 'Authentication credentials were not provided.'}, status=401)
        try:
            cashflow = CashFlow.objects.get(id=id, user=request.user)
        except CashFlow.DoesNotExist:
            return Response({'error': 'Not found'}, status=404)
        data = request.data
        serializer = CashFlowSerializer(cashflow, data=data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)


@api_view(['GET'])
@permission_classes([AllowAny])
def register_page(request):
    return render(request, 'transactions/register.html')


@api_view(['POST'])
@csrf_exempt
@permission_classes([])
def register_user(request):
    username = request.data.get('username')
    password = request.data.get('password')
    if not username or not password:
        return Response({'error': 'Имя пользователя и пароль обязательны'}, status=400)
    if get_user_model().objects.filter(username=username).exists():
        return Response({'error': 'Пользователь уже существует'}, status=400)
    user = get_user_model().objects.create_user(username=username, password=password)
    return Response({'success': 'Пользователь создан'})


@api_view(['GET'])
@permission_classes([AllowAny])
def login_page(request):
    return render(request, 'transactions/login.html')


@api_view(['POST'])
@csrf_exempt
@permission_classes([])
def login_user(request):
    username = request.data.get('username')
    password = request.data.get('password')
    user = authenticate(request, username=username, password=password)
    if user is not None:
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        })
    else:
        return Response({'error': 'Неверные данные'}, status=401)


@api_view(['POST'])
@csrf_exempt
@permission_classes([])
def refresh_token(request):
    refresh_token = request.data.get('refresh')
    if not refresh_token:
        return Response({'error': 'Refresh токен обязателен'}, status=400)
    
    try:
        refresh = RefreshToken(refresh_token)
        return Response({
            'access': str(refresh.access_token),
        })
    except Exception:
        return Response({'error': 'Недействительный refresh токен'}, status=401)

# Для работы html создайте файл templates/transactions/cashflow.html
