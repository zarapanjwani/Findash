from backend.db_helper import execute_query
import datetime
import random
import math

def generate_expense_chart(user_id):
    """Generate expense breakdown by category (pie chart data)"""
    now = datetime.datetime.now()
    current_month = now.month
    current_year = now.year
    
    # Get expense by category for current month
    query = """
        SELECT category, SUM(amount) as total
        FROM transactions
        WHERE user_id = %s AND type = 'expense'
        AND MONTH(date) = %s AND YEAR(date) = %s
        GROUP BY category
        ORDER BY total DESC
    """
    
    results = execute_query(query, (user_id, current_month, current_year), fetch=True)
    
    if not results:
        return {
            'success': True,
            'data': [],
            'message': 'No expense data available'
        }
    
    # Generate colors for each category
    colors = [
        '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF',
        '#FF9F40', '#FF6384', '#C9CBCF', '#4BC0C0', '#FF9F40'
    ]
    
    chart_data = []
    for i, row in enumerate(results):
        chart_data.append({
            'category': row['category'],
            'amount': float(row['total']),
            'color': colors[i % len(colors)]
        })
    
    return {
        'success': True,
        'data': chart_data,
        'total': sum(item['amount'] for item in chart_data)
    }

def generate_income_chart(user_id):
    """Generate income breakdown by category (pie chart data)"""
    now = datetime.datetime.now()
    current_month = now.month
    current_year = now.year
    
    # Get income by category for current month
    query = """
        SELECT category, SUM(amount) as total
        FROM transactions
        WHERE user_id = %s AND type = 'income'
        AND MONTH(date) = %s AND YEAR(date) = %s
        GROUP BY category
        ORDER BY total DESC
    """
    
    results = execute_query(query, (user_id, current_month, current_year), fetch=True)
    
    if not results:
        return {
            'success': True,
            'data': [],
            'message': 'No income data available'
        }
    
    colors = [
        '#4CAF50', '#8BC34A', '#CDDC39', '#FFC107', '#FF9800',
        '#FF5722', '#795548', '#9E9E9E', '#607D8B', '#3F51B5'
    ]
    
    chart_data = []
    for i, row in enumerate(results):
        chart_data.append({
            'category': row['category'],
            'amount': float(row['total']),
            'color': colors[i % len(colors)]
        })
    
    return {
        'success': True,
        'data': chart_data,
        'total': sum(item['amount'] for item in chart_data)
    }

def generate_monthly_trend(user_id):
    """Generate monthly income vs expense trend for last 6 months"""
    now = datetime.datetime.now()
    
    trend_data = []
    
    for i in range(5, -1, -1):
        # Calculate month and year
        target_date = now - datetime.timedelta(days=i*30)
        month = target_date.month
        year = target_date.year
        month_name = target_date.strftime('%b %Y')
        
        # Get income for this month
        income_query = """
            SELECT COALESCE(SUM(amount), 0) as total
            FROM transactions
            WHERE user_id = %s AND type = 'income'
            AND MONTH(date) = %s AND YEAR(date) = %s
        """
        income_result = execute_query(income_query, (user_id, month, year), fetch_one=True)
        income = float(income_result['total']) if income_result else 0.0
        
        # Get expense for this month
        expense_query = """
            SELECT COALESCE(SUM(amount), 0) as total
            FROM transactions
            WHERE user_id = %s AND type = 'expense'
            AND MONTH(date) = %s AND YEAR(date) = %s
        """
        expense_result = execute_query(expense_query, (user_id, month, year), fetch_one=True)
        expense = float(expense_result['total']) if expense_result else 0.0
        
        trend_data.append({
            'month': month_name,
            'income': round(income, 2),
            'expense': round(expense, 2),
            'net': round(income - expense, 2)
        })
    
    return {
        'success': True,
        'data': trend_data
    }

def generate_spending_pattern(user_id):
    """Analyze spending patterns by day of week"""
    query = """
        SELECT DAYOFWEEK(date) as day_num, SUM(amount) as total
        FROM transactions
        WHERE user_id = %s AND type = 'expense'
        AND date >= DATE_SUB(NOW(), INTERVAL 30 DAY)
        GROUP BY DAYOFWEEK(date)
        ORDER BY day_num
    """
    
    results = execute_query(query, (user_id,), fetch=True)
    
    day_names = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
    
    pattern_data = []
    if results:
        for row in results:
            day_index = int(row['day_num']) - 1  # MySQL DAYOFWEEK returns 1-7
            pattern_data.append({
                'day': day_names[day_index],
                'total': float(row['total'])
            })
    
    return {
        'success': True,
        'data': pattern_data
    }

def generate_category_comparison(user_id):
    """Compare spending across categories over time"""
    # Get top 5 expense categories
    top_categories_query = """
        SELECT category, SUM(amount) as total
        FROM transactions
        WHERE user_id = %s AND type = 'expense'
        AND date >= DATE_SUB(NOW(), INTERVAL 90 DAY)
        GROUP BY category
        ORDER BY total DESC
        LIMIT 5
    """
    
    categories = execute_query(top_categories_query, (user_id,), fetch=True)
    
    if not categories:
        return {
            'success': True,
            'data': [],
            'message': 'No data available'
        }
    
    comparison_data = []
    for cat in categories:
        category = cat['category']
        
        # Get monthly totals for this category
        monthly_query = """
            SELECT MONTH(date) as month, YEAR(date) as year, SUM(amount) as total
            FROM transactions
            WHERE user_id = %s AND type = 'expense' AND category = %s
            AND date >= DATE_SUB(NOW(), INTERVAL 90 DAY)
            GROUP BY MONTH(date), YEAR(date)
            ORDER BY year, month
        """
        
        monthly_data = execute_query(monthly_query, (user_id, category), fetch=True)
        
        comparison_data.append({
            'category': category,
            'monthly_totals': [float(row['total']) for row in monthly_data] if monthly_data else []
        })
    
    return {
        'success': True,
        'data': comparison_data
    }

def calculate_financial_health_score(user_id):
    """Calculate financial health score (0-100)"""
    now = datetime.datetime.now()
    current_month = now.month
    current_year = now.year
    
    score = 0
    factors = []
    
    # Factor 1: Savings Rate (30 points)
    income_query = """
        SELECT COALESCE(SUM(amount), 0) as total
        FROM transactions
        WHERE user_id = %s AND type = 'income'
        AND MONTH(date) = %s AND YEAR(date) = %s
    """
    income_result = execute_query(income_query, (user_id, current_month, current_year), fetch_one=True)
    income = float(income_result['total']) if income_result else 0.0
    
    expense_query = """
        SELECT COALESCE(SUM(amount), 0) as total
        FROM transactions
        WHERE user_id = %s AND type = 'expense'
        AND MONTH(date) = %s AND YEAR(date) = %s
    """
    expense_result = execute_query(expense_query, (user_id, current_month, current_year), fetch_one=True)
    expense = float(expense_result['total']) if expense_result else 0.0
    
    if income > 0:
        savings_rate = ((income - expense) / income) * 100
        savings_points = min(30, max(0, savings_rate * 0.6))
        score += savings_points
        factors.append({
            'name': 'Savings Rate',
            'value': round(savings_rate, 1),
            'points': round(savings_points, 1),
            'max_points': 30
        })
    
    # Factor 2: Budget Adherence (25 points)
    budgets = execute_query(
        "SELECT COUNT(*) as count FROM budgets WHERE user_id = %s AND month = %s AND year = %s",
        (user_id, current_month, current_year),
        fetch_one=True
    )
    
    if budgets and budgets['count'] > 0:
        budget_points = 25
        score += budget_points
        factors.append({
            'name': 'Budget Planning',
            'value': 'Active',
            'points': budget_points,
            'max_points': 25
        })
    
    # Factor 3: Transaction Tracking (20 points)
    trans_count = execute_query(
        """SELECT COUNT(*) as count FROM transactions 
           WHERE user_id = %s AND MONTH(date) = %s AND YEAR(date) = %s""",
        (user_id, current_month, current_year),
        fetch_one=True
    )
    
    if trans_count:
        count = trans_count['count']
        tracking_points = min(20, count * 2)
        score += tracking_points
        factors.append({
            'name': 'Transaction Tracking',
            'value': count,
            'points': round(tracking_points, 1),
            'max_points': 20
        })
    
    # Factor 4: Goal Setting (25 points)
    goals_count = execute_query(
        "SELECT COUNT(*) as count FROM goals WHERE user_id = %s AND status = 'active'",
        (user_id,),
        fetch_one=True
    )
    
    if goals_count and goals_count['count'] > 0:
        goal_points = min(25, goals_count['count'] * 10)
        score += goal_points
        factors.append({
            'name': 'Financial Goals',
            'value': goals_count['count'],
            'points': round(goal_points, 1),
            'max_points': 25
        })
    
    return {
        'success': True,
        'score': round(score, 1),
        'factors': factors,
        'rating': get_score_rating(score)
    }

def get_score_rating(score):
    """Get rating based on score"""
    if score >= 90:
        return 'Excellent'
    elif score >= 75:
        return 'Very Good'
    elif score >= 60:
        return 'Good'
    elif score >= 40:
        return 'Fair'
    else:
        return 'Needs Improvement'