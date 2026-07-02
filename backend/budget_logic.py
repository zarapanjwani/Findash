from backend.db_helper import execute_query
import datetime

def set_budget(user_id, data):
    """Set or update budget for a category"""
    category = data.get('category', '').strip()
    budget_amount = data.get('amount', 0)
    month = data.get('month')
    year = data.get('year')
    
    # Use current month/year if not provided
    if not month or not year:
        now = datetime.datetime.now()
        month = now.month
        year = now.year
    
    # Validation
    if not category:
        return {'success': False, 'message': 'Category is required!'}
    
    try:
        budget_amount = float(budget_amount)
        if budget_amount <= 0:
            return {'success': False, 'message': 'Budget amount must be greater than 0!'}
    except (ValueError, TypeError):
        return {'success': False, 'message': 'Invalid budget amount!'}
    
    # Check if budget already exists
    existing = execute_query(
        "SELECT id FROM budgets WHERE user_id = %s AND category = %s AND month = %s AND year = %s",
        (user_id, category, month, year),
        fetch_one=True
    )
    
    if existing:
        # Update existing budget
        result = execute_query(
            "UPDATE budgets SET budget_amount = %s WHERE id = %s",
            (budget_amount, existing['id'])
        )
        message = 'Budget updated successfully!'
    else:
        # Insert new budget
        result = execute_query(
            "INSERT INTO budgets (user_id, category, budget_amount, month, year) VALUES (%s, %s, %s, %s, %s)",
            (user_id, category, budget_amount, month, year)
        )
        message = 'Budget set successfully!'
    
    if result is not None:
        return {'success': True, 'message': message}
    else:
        return {'success': False, 'message': 'Failed to set budget!'}

def get_budgets(user_id, month=None, year=None):
    """Get all budgets for user"""
    # Use current month/year if not provided
    if not month or not year:
        now = datetime.datetime.now()
        month = now.month
        year = now.year
    
    budgets = execute_query(
        "SELECT * FROM budgets WHERE user_id = %s AND month = %s AND year = %s ORDER BY category",
        (user_id, month, year),
        fetch=True
    )
    
    return {
        'success': True,
        'budgets': budgets or [],
        'month': month,
        'year': year
    }

def calculate_budget_status(user_id, month=None, year=None):
    """Calculate budget vs actual spending"""
    # Use current month/year if not provided
    if not month or not year:
        now = datetime.datetime.now()
        month = now.month
        year = now.year
    
    # Get all budgets
    budgets = execute_query(
        "SELECT category, budget_amount FROM budgets WHERE user_id = %s AND month = %s AND year = %s",
        (user_id, month, year),
        fetch=True
    )
    
    if not budgets:
        return {
            'success': True,
            'status': [],
            'total_budget': 0,
            'total_spent': 0,
            'message': 'No budgets set for this period'
        }
    
    status_list = []
    total_budget = 0
    total_spent = 0
    
    for budget in budgets:
        category = budget['category']
        budget_amount = float(budget['budget_amount'])
        total_budget += budget_amount
        
        # Get spent amount for this category
        spent_result = execute_query(
            """SELECT COALESCE(SUM(amount), 0) as spent 
               FROM transactions 
               WHERE user_id = %s AND type = 'expense' AND category = %s 
               AND MONTH(date) = %s AND YEAR(date) = %s""",
            (user_id, category, month, year),
            fetch_one=True
        )
        
        spent = float(spent_result['spent']) if spent_result else 0.0
        total_spent += spent
        
        remaining = budget_amount - spent
        percentage = (spent / budget_amount * 100) if budget_amount > 0 else 0
        
        # Determine status
        if percentage >= 100:
            status = 'over'
        elif percentage >= 80:
            status = 'warning'
        else:
            status = 'good'
        
        status_list.append({
            'category': category,
            'budget': round(budget_amount, 2),
            'spent': round(spent, 2),
            'remaining': round(remaining, 2),
            'percentage': round(percentage, 1),
            'status': status
        })
    
    return {
        'success': True,
        'status': status_list,
        'total_budget': round(total_budget, 2),
        'total_spent': round(total_spent, 2),
        'total_remaining': round(total_budget - total_spent, 2),
        'month': month,
        'year': year
    }

def delete_budget(user_id, category, month, year):
    """Delete a budget"""
    result = execute_query(
        "DELETE FROM budgets WHERE user_id = %s AND category = %s AND month = %s AND year = %s",
        (user_id, category, month, year)
    )
    
    if result is not None:
        return {'success': True, 'message': 'Budget deleted successfully!'}
    else:
        return {'success': False, 'message': 'Failed to delete budget!'}

def get_budget_recommendations(user_id):
    """Get budget recommendations based on past spending"""
    # Get average spending by category over last 3 months
    three_months_ago = datetime.datetime.now() - datetime.timedelta(days=90)
    
    query = """
        SELECT category, AVG(monthly_total) as avg_amount
        FROM (
            SELECT category, MONTH(date) as month, YEAR(date) as year, SUM(amount) as monthly_total
            FROM transactions
            WHERE user_id = %s AND type = 'expense' AND date >= %s
            GROUP BY category, MONTH(date), YEAR(date)
        ) as monthly_totals
        GROUP BY category
        ORDER BY avg_amount DESC
    """
    
    results = execute_query(query, (user_id, three_months_ago.strftime('%Y-%m-%d')), fetch=True)
    
    recommendations = []
    if results:
        for row in results:
            # Recommend 10% more than average to have buffer
            recommended = float(row['avg_amount']) * 1.1
            recommendations.append({
                'category': row['category'],
                'recommended_amount': round(recommended, 2)
            })
    
    return {
        'success': True,
        'recommendations': recommendations
    }