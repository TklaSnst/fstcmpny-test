from django.urls import path
from .views import transactions_root, cashflow_add, cashflow_add_page, cashflow_delete, cashflow_edit, register_page, register_user, login_page, login_user, refresh_token

urlpatterns = [
    path('', transactions_root, name='transactions_root'),
    path('cashflow/add/', cashflow_add_page, name='cashflow_add_page'),
    path('cashflow/add/submit/', cashflow_add, name='cashflow_add'),
    path('cashflow/delete/<int:id>/', cashflow_delete, name='cashflow_delete'),
    path('cashflow/edit/<int:id>/', cashflow_edit, name='cashflow_edit'),
    path('user/register/', register_page, name='register_page'),
    path('user/register/submit/', register_user, name='register_user'),
    path('user/login/', login_page, name='login_page'),
    path('user/login/submit/', login_user, name='login_user'),
    path('user/refresh/', refresh_token, name='refresh_token'),
] 
