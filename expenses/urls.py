
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('add-expense/', views.add_expense, name='add_expense'),

    path('transactions/', views.transactions, name='transactions'),

    path('delete-expense/<int:expense_id>/', views.delete_expense, name='delete_expense'),
    path('delete-income/<int:income_id>/', views.delete_income, name='delete_income'),

    path('edit-expense/<int:expense_id>/', views.edit_expense, name='edit_expense'),

    path('add-income/', views.add_income, name='add_income'),
    
    path('category-analysis/', views.category_analysis, name='category_analysis'),
    
    path('monthly-report/', views.monthly_report, name='monthly_report'),
    
    path('edit-income/<int:income_id>/', views.edit_income, name='edit_income'),
    
    path('add-budget/', views.add_budget, name='add_budget'),
    
    path('budget-history/', views.budget_history, name='budget_history'),
    
    path('edit-budget/<int:budget_id>/', views.edit_budget, name='edit_budget'),
    
    path('register/', views.register, name='register'),
    
    path('login/', views.user_login, name='login'),
    
    path('logout/', views.user_logout, name='logout'),
    
    path('export-transactions/', views.export_transactions, name='export_transactions'),
    
    path('export-pdf/', views.export_pdf, name='export_pdf'),
]
