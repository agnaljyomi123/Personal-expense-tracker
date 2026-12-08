
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum
from django.db.models.functions import TruncMonth
from .models import Expense, Income, Budget
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
import csv
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from io import BytesIO



    
@login_required
def home(request):

    user_expenses = Expense.objects.filter(user=request.user)
    user_incomes = Income.objects.filter(user=request.user)
    
    # Current month expenses
    current_month_expenses = user_expenses.filter(
        date__year=timezone.now().year,
        date__month=timezone.now().month
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Previous month expenses
    previous_month = timezone.now().replace(day=1) - timezone.timedelta(days=1)

    previous_month_expenses = user_expenses.filter(
        date__year=previous_month.year,
        date__month=previous_month.month
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Compare monthly expenses
    expense_difference = current_month_expenses - previous_month_expenses

    total_expenses = user_expenses.aggregate(
        total=Sum('amount')
    )['total'] or 0

    total_income = user_incomes.aggregate(
        total=Sum('amount')
    )['total'] or 0

    # PASTE THE NEW CALCULATIONS HERE

    # Calculate total savings
    total_savings = total_income - total_expenses

    # Calculate savings percentage
    savings_percentage = (
        (total_savings / total_income) * 100
        if total_income > 0 else 0
    )

    # Find highest spending category
    highest_category = user_expenses.values(
        'category'
    ).annotate(
        total=Sum('amount')
    ).order_by('-total').first()

    highest_spending_category = (
        highest_category['category']
        if highest_category else 'No expenses'
    )

    # Calculate average expense
    average_expense = user_expenses.aggregate(
        total=Sum('amount')
    )['total'] or 0

    expense_count = user_expenses.count()

    average_expense = (
        average_expense / expense_count
        if expense_count > 0 else 0
    )

    # KEEP YOUR REMAINING EXISTING HOME FUNCTION BELOW


    # Calculate available balance
    balance = total_income - total_expenses

    if balance > 0:
        financial_message = "Great! You are saving money."

    elif balance == 0:
        financial_message = "Your income and expenses are balanced."

    else:
        financial_message = "Warning! Your expenses are higher than your income."

    # Get monthly expenses
    monthly_expenses = user_expenses.annotate(
        month=TruncMonth('date')
    ).values('month').annotate(
        total=Sum('amount')
    )

    # Get monthly income
    monthly_income = user_incomes.annotate(
        month=TruncMonth('date')
    ).values('month').annotate(
        total=Sum('amount')
    )

    # Prepare monthly data
    monthly_data = {}

    for item in monthly_expenses:
        month = item['month']

        monthly_data[month] = {
            'expense': float(item['total']),
            'income': 0
        }

    for item in monthly_income:
        month = item['month']

        if month not in monthly_data:
            monthly_data[month] = {
                'expense': 0,
                'income': 0
            }

        monthly_data[month]['income'] = float(item['total'])

    # Sort months chronologically
    sorted_months = sorted(monthly_data.keys())

    chart_labels = [
        month.strftime('%B %Y')
        for month in sorted_months
    ]

    expense_values = [
        monthly_data[month]['expense']
        for month in sorted_months
    ]

    income_values = [
        monthly_data[month]['income']
        for month in sorted_months
    ]

    savings_values = [
        monthly_data[month]['income'] - monthly_data[month]['expense']
        for month in sorted_months
    ]

    # Get the 5 most recent expenses
    recent_expenses = user_expenses.order_by('-date')[:5]

    # Get the 5 most recent incomes
    recent_incomes = user_incomes.order_by('-date')[:5]
    
        # Current month income
    current_month_income = user_incomes.filter(
        date__year=timezone.localdate().year,
        date__month=timezone.localdate().month
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Current month savings
    current_month_savings = (
        current_month_income - current_month_expenses
    )

    # Total number of transactions
    total_transactions = (
        user_expenses.count() + user_incomes.count()
    )

    # Combine recent expenses and incomes
    recent_transactions = []

    for expense in user_expenses.order_by('-date')[:5]:
        recent_transactions.append({
            'type': 'Expense',
            'amount': expense.amount,
            'category': expense.category,
            'date': expense.date,
        })

    for income in user_incomes.order_by('-date')[:5]:
        recent_transactions.append({
            'type': 'Income',
            'amount': income.amount,
            'category': income.source,
            'date': income.date,
        })

    recent_transactions.sort(
        key=lambda item: item['date'],
        reverse=True
    )

    recent_transactions = recent_transactions[:5]

    # Get the current month
    current_month = timezone.localdate().replace(day=1)

    # Get this user's current month's budget
    budget = Budget.objects.filter(
        user=request.user,
        month=current_month
    ).first()

    # Calculate this user's monthly expenses
    monthly_total_expenses = user_expenses.filter(
        date__year=current_month.year,
        date__month=current_month.month
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    # Calculate remaining budget
    if budget:
        remaining_budget = budget.amount - monthly_total_expenses

        budget_percentage = (
            monthly_total_expenses / budget.amount
        ) * 100

        if remaining_budget < 0:
            budget_message = "Warning! You have exceeded your monthly budget."

        elif budget_percentage >= 80:
            budget_message = "Alert! You have used 80% or more of your monthly budget."

        else:
            budget_message = "You are within your monthly budget."

    else:
        remaining_budget = 0
        budget_percentage = 0
        budget_message = "Please set a monthly budget."

    return render(
        request,
        'expenses/home.html',
        {
            'total_expenses': total_expenses,
            'total_income': total_income,
            'total_savings': total_savings,
            'savings_percentage': savings_percentage,
            'highest_spending_category': highest_spending_category,
            'average_expense': average_expense,
            'balance': balance,
            'chart_labels': chart_labels,
            'expense_values': expense_values,
            'income_values': income_values,
            'savings_values': savings_values,
            'financial_message': financial_message,
            'recent_expenses': recent_expenses,
            'recent_incomes': recent_incomes,
            'budget': budget,
            'monthly_total_expenses': monthly_total_expenses,
            'remaining_budget': remaining_budget,
            'budget_percentage': budget_percentage,
            'budget_message': budget_message,
            'current_month_income': current_month_income,
            'current_month_savings': current_month_savings,
            'total_transactions': total_transactions,
            'recent_transactions': recent_transactions,
            'current_month_expenses': current_month_expenses,
            'previous_month_expenses': previous_month_expenses,
            'expense_difference': expense_difference,
        }
    )


@login_required
def add_expense(request):

    if request.method == 'POST':

        amount = request.POST.get('amount')
        category = request.POST.get('category')
        description = request.POST.get('description')
        date = request.POST.get('date')

        Expense.objects.create(
    user=request.user,
    amount=amount,
    category=category,
    description=description,
    date=date
)

        return redirect('home')

    return render(request, 'expenses/add_expense.html')







@login_required
def transactions(request):

    expenses = Expense.objects.filter(
        user=request.user
    )

    incomes = Income.objects.filter(
        user=request.user
    )

    # Search
    search_query = request.GET.get('search', '')

    if search_query:
        from django.db.models import Q

        expenses = expenses.filter(
            Q(category__icontains=search_query) |
            Q(description__icontains=search_query)
        )

        incomes = incomes.filter(
            Q(source__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # Filter by month and year
    selected_month = request.GET.get('month', '')
    selected_year = request.GET.get('year', '')

    if selected_month:
        expenses = expenses.filter(date__month=selected_month)
        incomes = incomes.filter(date__month=selected_month)

    if selected_year:
        expenses = expenses.filter(date__year=selected_year)
        incomes = incomes.filter(date__year=selected_year)

    # Filter by transaction type
    transaction_type = request.GET.get('type', '')

    if transaction_type == 'expense':
        incomes = incomes.none()

    elif transaction_type == 'income':
        expenses = expenses.none()

    # Sorting
    sort_by = request.GET.get('sort', 'date_desc')

    if sort_by == 'date_asc':
        expenses = expenses.order_by('date')
        incomes = incomes.order_by('date')

    elif sort_by == 'amount_desc':
        expenses = expenses.order_by('-amount')
        incomes = incomes.order_by('-amount')

    elif sort_by == 'amount_asc':
        expenses = expenses.order_by('amount')
        incomes = incomes.order_by('amount')

    else:
        expenses = expenses.order_by('-date')
        incomes = incomes.order_by('-date')

    total_expenses = expenses.aggregate(
        total=Sum('amount')
    )['total'] or 0

    total_income = incomes.aggregate(
        total=Sum('amount')
    )['total'] or 0

    return render(
        request,
        'expenses/transactions.html',
        {
            'expenses': expenses,
            'incomes': incomes,
            'total_expenses': total_expenses,
            'total_income': total_income,
            'selected_month': selected_month,
            'selected_year': selected_year,
            'search_query': search_query,
            'transaction_type': transaction_type,
            'sort_by': sort_by,
        }
    )




@login_required
def delete_expense(request, expense_id):

    if request.method == 'POST':
        expense = get_object_or_404(
            Expense,
            id=expense_id,
            user=request.user
        )
        expense.delete()

    return redirect('transactions')


@login_required
def edit_expense(request, expense_id):

    expense = get_object_or_404(
    Expense,
    id=expense_id,
    user=request.user
)

    if request.method == 'POST':

        expense.amount = request.POST.get('amount')

        expense.category = request.POST.get('category')

        expense.description = request.POST.get('description')

        expense.date = request.POST.get('date')

        expense.save()

        return redirect('transactions')

    return render(
        request,
        'expenses/edit_expense.html',
        {'expense': expense}
    )
@login_required
def add_income(request):

    if request.method == 'POST':

        amount = request.POST.get('amount')

        source = request.POST.get('source')

        description = request.POST.get('description')

        date = request.POST.get('date')

        Income.objects.create(
            user=request.user,
            amount=amount,
            source=source,
            description=description,
            date=date
        )

        return redirect('home')

    return render(request, 'expenses/add_income.html')


@login_required
def category_analysis(request):

    category_totals = list(
        Expense.objects.filter(user=request.user).values('category').annotate(
            total=Sum('amount')
        ).order_by('-total')
    )

    chart_labels = [
        item['category'] for item in category_totals
    ]

    chart_values = [
        float(item['total']) for item in category_totals
    ]

    return render(
        request,
        'expenses/category_analysis.html',
        {
            'category_totals': category_totals,
            'chart_labels': chart_labels,
            'chart_values': chart_values,
        }
    )



@login_required
def monthly_report(request):

    monthly_expenses = list(
        Expense.objects.filter(user=request.user).annotate(
            month=TruncMonth('date')
        ).values('month').annotate(
            total=Sum('amount')
        ).order_by('month')
    )

    monthly_incomes = list(
        Income.objects.filter(user=request.user).annotate(
            month=TruncMonth('date')
        ).values('month').annotate(
            total=Sum('amount')
        ).order_by('month')
    )

    monthly_savings = []

    for income in monthly_incomes:

        month = income['month']

        total_income = income['total']

        expense = next(
            (item for item in monthly_expenses if item['month'] == month),
            None
        )

        total_expenses = expense['total'] if expense else 0

        savings = total_income - total_expenses

        monthly_savings.append({
            'month': month,
            'income': total_income,
            'expenses': total_expenses,
            'savings': savings,
        })

    return render(
        request,
        'expenses/monthly_report.html',
        {
            'monthly_expenses': monthly_expenses,
            'monthly_incomes': monthly_incomes,
            'monthly_savings': monthly_savings,
        }
    )
    
    

@login_required
def edit_income(request, income_id):

    income = get_object_or_404(
    Income,
    id=income_id,
    user=request.user
)

    if request.method == 'POST':

        income.amount = request.POST.get('amount')
        income.source = request.POST.get('source')
        income.description = request.POST.get('description')
        income.date = request.POST.get('date')

        income.save()

        return redirect('transactions')

    return render(
        request,
        'expenses/edit_income.html',
        {'income': income}
    )

@login_required
def delete_income(request, income_id):

    if request.method == 'POST':

        income = get_object_or_404(
    Income,
    id=income_id,
    user=request.user
)

        income.delete()

    return redirect('transactions')

@login_required
def add_budget(request):

    if request.method == 'POST':

        month = request.POST.get('month')
        amount = request.POST.get('amount')

        Budget.objects.create(
    user=request.user,
    month=month + '-01',
    amount=amount
)

        return redirect('home')

    return render(request, 'expenses/add_budget.html')

@login_required
def budget_history(request):

    budgets = Budget.objects.filter(
        user=request.user
    ).order_by('-month')

    budget_history_data = []

    for budget in budgets:

        total_spent = Expense.objects.filter(
            user=request.user,
            date__year=budget.month.year,
            date__month=budget.month.month
        ).aggregate(
            total=Sum('amount')
        )['total'] or 0

        remaining = budget.amount - total_spent

        budget_history_data.append({
            'id': budget.id,
            'month': budget.month,
            'amount': budget.amount,
            'total_spent': total_spent,
            'remaining': remaining,
        })

    return render(request, 'expenses/budget_history.html', {
        'budget_history': budget_history_data
    })
    
@login_required
def edit_budget(request, budget_id):

    budget = get_object_or_404(
    Budget,
    id=budget_id,
    user=request.user
)

    if request.method == 'POST':

        month = request.POST.get('month')
        amount = request.POST.get('amount')

        budget.month = month + '-01'
        budget.amount = amount

        budget.save()

        return redirect('budget_history')

    return render(
        request,
        'expenses/edit_budget.html',
        {'budget': budget}
    )
    
    
def register(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('register')

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "Registration successful!")

        return redirect('login')

    return render(request, 'expenses/register.html')


def user_login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')

        else:
            messages.error(request, "Invalid username or password.")

            return redirect('login')

    return render(request, 'expenses/login.html')

def user_logout(request):
    logout(request)
    return redirect('login')


@login_required
def export_transactions(request):

    response = HttpResponse(
        content_type='text/csv'
    )

    response['Content-Disposition'] = (
        'attachment; filename="my_transactions.csv"'
    )

    writer = csv.writer(response)

    writer.writerow([
        'Type',
        'Amount',
        'Category / Source',
        'Description',
        'Date'
    ])

    expenses = Expense.objects.filter(
        user=request.user
    )

    incomes = Income.objects.filter(
        user=request.user
    )

    for expense in expenses:
        writer.writerow([
            'Expense',
            expense.amount,
            expense.category,
            expense.description,
            expense.date
        ])

    for income in incomes:
        writer.writerow([
            'Income',
            income.amount,
            income.source,
            income.description,
            income.date
        ])

    return response

@login_required
def export_pdf(request):

    response = HttpResponse(
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        'attachment; filename="my_transactions.pdf"'
    )

    p = canvas.Canvas(response, pagesize=A4)

    width, height = A4

    y = height - 50

    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, y, "Personal Expense Tracker Report")

    y -= 25

    p.setFont("Helvetica", 10)
    p.drawString(
        50, y,
        "Report Date: " + str(timezone.localdate())
    )

    y -= 35

    # Calculate financial summary
    total_expenses = Expense.objects.filter(
        user=request.user
    ).aggregate(total=Sum('amount'))['total'] or 0

    total_income = Income.objects.filter(
        user=request.user
    ).aggregate(total=Sum('amount'))['total'] or 0

    total_savings = total_income - total_expenses

    # Display financial summary
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, "Financial Summary")

    y -= 25

    p.setFont("Helvetica", 10)

    p.drawString(50, y, f"Total Income: Rs. {total_income}")
    y -= 20

    p.drawString(50, y, f"Total Expenses: Rs. {total_expenses}")
    y -= 20

    p.drawString(50, y, f"Net Savings: Rs. {total_savings}")

    y -= 40

    p.setFont("Helvetica-Bold", 11)
    p.drawString(50, y, "Type")
    p.drawString(120, y, "Amount")
    p.drawString(210, y, "Category / Source")
    p.drawString(370, y, "Date")

    y -= 25

    p.setFont("Helvetica", 9)

    expenses = Expense.objects.filter(
        user=request.user
    ).order_by('-date')

    incomes = Income.objects.filter(
        user=request.user
    ).order_by('-date')

    transactions = []

    for expense in expenses:
        transactions.append((
            'Expense',
            str(expense.amount),
            expense.category,
            str(expense.date)
        ))

    for income in incomes:
        transactions.append((
            'Income',
            str(income.amount),
            income.source,
            str(income.date)
        ))

    for transaction in transactions:

        if y < 50:
            p.showPage()
            y = height - 50
            p.setFont("Helvetica", 9)

        p.drawString(50, y, transaction[0])
        p.drawString(120, y, transaction[1])
        p.drawString(210, y, transaction[2][:25])
        p.drawString(370, y, transaction[3])

        y -= 20

    p.save()

    return response