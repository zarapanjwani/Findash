from backend.db_helper import execute_query
import datetime

def get_dashboard_data(user_id):
    """Fetch comprehensive dashboard data"""
    
    # Get current month/year
    now = datetime.datetime.now()
    current_month = now.month
    current_year = now.year
    
    # Calculate total income (all time)
    total_income_query = """
        SELECT COALESCE(SUM(amount), 0) as total 
        FROM transactions 
        WHERE user_id = %s AND type = 'income'
    """
    total_income_result = execute_query(total_income_query, (user_id,), fetch_one=True)
    total_income = float(total_income_result['total']) if total_income_result else 0.0
    
    # Calculate total expenses (all time)
    total_expense_query = """
        SELECT COALESCE(SUM(amount), 0) as total 
        FROM transactions 
        WHERE user_id = %s AND type = 'expense'
    """
    total_expense_result = execute_query(total_expense_query, (user_id,), fetch_one=True)
    total_expense = float(total_expense_result['total']) if total_expense_result else 0.0
    
    # Calculate savings
    savings = total_income - total_expense
    
    # Monthly income
    monthly_income_query = """
        SELECT COALESCE(SUM(amount), 0) as total 
        FROM transactions 
        WHERE user_id = %s AND type = 'income' 
        AND MONTH(date) = %s AND YEAR(date) = %s
    """
    monthly_income_result = execute_query(
        monthly_income_query, 
        (user_id, current_month, current_year), 
        fetch_one=True
    )
    monthly_income = float(monthly_income_result['total']) if monthly_income_result else 0.0
    
    # Monthly expenses
    monthly_expense_query = """
        SELECT COALESCE(SUM(amount), 0) as total 
        FROM transactions 
        WHERE user_id = %s AND type = 'expense' 
        AND MONTH(date) = %s AND YEAR(date) = %s
    """
    monthly_expense_result = execute_query(
        monthly_expense_query, 
        (user_id, current_month, current_year), 
        fetch_one=True
    )
    monthly_expense = float(monthly_expense_result['total']) if monthly_expense_result else 0.0
    
    # Recent transactions (last 5)
    recent_transactions_query = """
        SELECT id, type, category, amount, description, date 
        FROM transactions 
        WHERE user_id = %s 
        ORDER BY date DESC, id DESC 
        LIMIT 5
    """
    recent_transactions = execute_query(recent_transactions_query, (user_id,), fetch=True)
    
    # Active goals count
    active_goals_query = """
        SELECT COUNT(*) as count 
        FROM goals 
        WHERE user_id = %s AND status = 'active'
    """
    active_goals_result = execute_query(active_goals_query, (user_id,), fetch_one=True)
    active_goals = int(active_goals_result['count']) if active_goals_result else 0
    
    # Budget status
    budget_query = """
        SELECT category, budget_amount 
        FROM budgets 
        WHERE user_id = %s AND month = %s AND year = %s
    """
    budgets = execute_query(budget_query, (user_id, current_month, current_year), fetch=True)
    
    budget_status = []
    if budgets:
        for budget in budgets:
            category = budget['category']
            budget_amount = float(budget['budget_amount'])
            
            # Get spent amount for this category
            spent_query = """
                SELECT COALESCE(SUM(amount), 0) as spent 
                FROM transactions 
                WHERE user_id = %s AND type = 'expense' AND category = %s 
                AND MONTH(date) = %s AND YEAR(date) = %s
            """
            spent_result = execute_query(
                spent_query, 
                (user_id, category, current_month, current_year), 
                fetch_one=True
            )
            spent = float(spent_result['spent']) if spent_result else 0.0
            
            percentage = (spent / budget_amount * 100) if budget_amount > 0 else 0
            
            budget_status.append({
                'category': category,
                'budget': budget_amount,
                'spent': spent,
                'remaining': budget_amount - spent,
                'percentage': round(percentage, 1)
            })
    
    return {
        'success': True,
        'total_income': round(total_income, 2),
        'total_expense': round(total_expense, 2),
        'savings': round(savings, 2),
        'monthly_income': round(monthly_income, 2),
        'monthly_expense': round(monthly_expense, 2),
        'recent_transactions': recent_transactions or [],
        'active_goals': active_goals,
        'budget_status': budget_status,
        'current_month': now.strftime('%B %Y')
    }

def get_monthly_summary(user_id, month, year):
    """Get summary for specific month"""
    income_query = """
        SELECT COALESCE(SUM(amount), 0) as total 
        FROM transactions 
        WHERE user_id = %s AND type = 'income' 
        AND MONTH(date) = %s AND YEAR(date) = %s
    """
    income_result = execute_query(income_query, (user_id, month, year), fetch_one=True)
    income = float(income_result['total']) if income_result else 0.0
    
    expense_query = """
        SELECT COALESCE(SUM(amount), 0) as total 
        FROM transactions 
        WHERE user_id = %s AND type = 'expense' 
        AND MONTH(date) = %s AND YEAR(date) = %s
    """
    expense_result = execute_query(expense_query, (user_id, month, year), fetch_one=True)
    expense = float(expense_result['total']) if expense_result else 0.0
    
    return {
        'month': month,
        'year': year,
        'income': round(income, 2),
        'expense': round(expense, 2),
        'net': round(income - expense, 2)
    }