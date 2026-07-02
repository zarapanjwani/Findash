from backend.db_helper import execute_query
import datetime
import random
import math

def generate_insights(user_id):
    """Generate financial insights using mathematical analysis"""
    insights = []
    
    # Get current month data
    now = datetime.datetime.now()
    current_month = now.month
    current_year = now.year
    
    # Insight 1: Spending Trend Analysis
    spending_trend = analyze_spending_trend(user_id)
    if spending_trend:
        insights.append(spending_trend)
    
    # Insight 2: Top Expense Category
    top_category = analyze_top_category(user_id)
    if top_category:
        insights.append(top_category)
    
    # Insight 3: Savings Rate Analysis
    savings_analysis = analyze_savings_rate(user_id)
    if savings_analysis:
        insights.append(savings_analysis)
    
    # Insight 4: Budget Performance
    budget_performance = analyze_budget_performance(user_id)
    if budget_performance:
        insights.append(budget_performance)
    
    # Insight 5: Unusual Spending Detection
    unusual_spending = detect_unusual_spending(user_id)
    if unusual_spending:
        insights.append(unusual_spending)
    
    # Insight 6: Goal Progress Prediction
    goal_prediction = predict_goal_completion(user_id)
    if goal_prediction:
        insights.append(goal_prediction)
    
    return {
        'success': True,
        'insights': insights,
        'generated_at': now.strftime('%Y-%m-%d %H:%M:%S')
    }

def analyze_spending_trend(user_id):
    """Analyze spending trend using moving average"""
    # Get last 6 months of spending
    months_data = []
    now = datetime.datetime.now()
    
    for i in range(5, -1, -1):
        target_date = now - datetime.timedelta(days=i*30)
        month = target_date.month
        year = target_date.year
        
        query = """
            SELECT COALESCE(SUM(amount), 0) as total
            FROM transactions
            WHERE user_id = %s AND type = 'expense'
            AND MONTH(date) = %s AND YEAR(date) = %s
        """
        result = execute_query(query, (user_id, month, year), fetch_one=True)
        months_data.append(float(result['total']) if result else 0.0)
    
    # Calculate trend using simple linear regression
    if sum(months_data) == 0:
        return None
    
    # Calculate average of first 3 months vs last 3 months
    first_half_avg = sum(months_data[:3]) / 3
    second_half_avg = sum(months_data[3:]) / 3
    
    trend_percentage = ((second_half_avg - first_half_avg) / first_half_avg * 100) if first_half_avg > 0 else 0
    
    if trend_percentage > 10:
        trend = "increasing"
        icon = "📈"
        color = "red"
        message = f"Your spending has increased by {abs(round(trend_percentage, 1))}% over the last 6 months. Consider reviewing your budget!"
    elif trend_percentage < -10:
        trend = "decreasing"
        icon = "📉"
        color = "green"
        message = f"Great job! Your spending has decreased by {abs(round(trend_percentage, 1))}% over the last 6 months."
    else:
        trend = "stable"
        icon = "📊"
        color = "blue"
        message = "Your spending has been relatively stable over the last 6 months."
    
    return {
        'title': 'Spending Trend',
        'icon': icon,
        'color': color,
        'message': message,
        'trend': trend,
        'percentage': round(trend_percentage, 1)
    }

def analyze_top_category(user_id):
    """Find top expense category"""
    now = datetime.datetime.now()
    current_month = now.month
    current_year = now.year
    
    query = """
        SELECT category, SUM(amount) as total, COUNT(*) as count
        FROM transactions
        WHERE user_id = %s AND type = 'expense'
        AND MONTH(date) = %s AND YEAR(date) = %s
        GROUP BY category
        ORDER BY total DESC
        LIMIT 1
    """
    
    result = execute_query(query, (user_id, current_month, current_year), fetch_one=True)
    
    if not result or float(result['total']) == 0:
        return None
    
    category = result['category']
    total = float(result['total'])
    count = result['count']
    
    # Get total expenses
    total_query = """
        SELECT COALESCE(SUM(amount), 0) as total
        FROM transactions
        WHERE user_id = %s AND type = 'expense'
        AND MONTH(date) = %s AND YEAR(date) = %s
    """
    total_result = execute_query(total_query, (user_id, current_month, current_year), fetch_one=True)
    total_expense = float(total_result['total']) if total_result else 0.0
    
    percentage = (total / total_expense * 100) if total_expense > 0 else 0
    
    return {
        'title': 'Top Spending Category',
        'icon': '🎯',
        'color': 'purple',
        'message': f"You spent ₹{round(total, 2)} on {category} this month ({round(percentage, 1)}% of total expenses) across {count} transactions.",
        'category': category,
        'amount': round(total, 2),
        'percentage': round(percentage, 1)
    }

def analyze_savings_rate(user_id):
    """Analyze savings rate"""
    now = datetime.datetime.now()
    current_month = now.month
    current_year = now.year
    
    # Get income
    income_query = """
        SELECT COALESCE(SUM(amount), 0) as total
        FROM transactions
        WHERE user_id = %s AND type = 'income'
        AND MONTH(date) = %s AND YEAR(date) = %s
    """
    income_result = execute_query(income_query, (user_id, current_month, current_year), fetch_one=True)
    income = float(income_result['total']) if income_result else 0.0
    
    # Get expenses
    expense_query = """
        SELECT COALESCE(SUM(amount), 0) as total
        FROM transactions
        WHERE user_id = %s AND type = 'expense'
        AND MONTH(date) = %s AND YEAR(date) = %s
    """
    expense_result = execute_query(expense_query, (user_id, current_month, current_year), fetch_one=True)
    expense = float(expense_result['total']) if expense_result else 0.0
    
    if income == 0:
        return None
    
    savings = income - expense
    savings_rate = (savings / income * 100) if income > 0 else 0
    
    if savings_rate >= 30:
        color = "green"
        icon = "💰"
        message = f"Excellent! You're saving {round(savings_rate, 1)}% of your income. Keep up the great work!"
    elif savings_rate >= 20:
        color = "blue"
        icon = "💵"
        message = f"Good job! You're saving {round(savings_rate, 1)}% of your income. Try to reach 30% for optimal savings."
    elif savings_rate >= 10:
        color = "orange"
        icon = "💸"
        message = f"You're saving {round(savings_rate, 1)}% of your income. Consider increasing this to at least 20%."
    elif savings_rate > 0:
        color = "red"
        icon = "⚠️"
        message = f"Your savings rate is only {round(savings_rate, 1)}%. Try to reduce expenses to save more."
    else:
        color = "red"
        icon = "🚨"
        message = "You're spending more than you earn! Review your expenses immediately."
    
    return {
        'title': 'Savings Rate',
        'icon': icon,
        'color': color,
        'message': message,
        'rate': round(savings_rate, 1),
        'amount': round(savings, 2)
    }

def analyze_budget_performance(user_id):
    """Analyze budget adherence"""
    now = datetime.datetime.now()
    current_month = now.month
    current_year = now.year
    
    # Get budgets
    budgets = execute_query(
        "SELECT COUNT(*) as count FROM budgets WHERE user_id = %s AND month = %s AND year = %s",
        (user_id, current_month, current_year),
        fetch_one=True
    )
    
    if not budgets or budgets['count'] == 0:
        return {
            'title': 'Budget Status',
            'icon': '📋',
            'color': 'gray',
            'message': "You haven't set any budgets for this month. Start budgeting to better control your spending!"
        }
    
    # Calculate budget adherence
    budget_query = """
        SELECT category, budget_amount FROM budgets 
        WHERE user_id = %s AND month = %s AND year = %s
    """
    budget_list = execute_query(budget_query, (user_id, current_month, current_year), fetch=True)
    
    over_budget_count = 0
    within_budget_count = 0
    
    for budget in budget_list:
        category = budget['category']
        budget_amount = float(budget['budget_amount'])
        
        spent_query = """
            SELECT COALESCE(SUM(amount), 0) as spent
            FROM transactions
            WHERE user_id = %s AND type = 'expense' AND category = %s
            AND MONTH(date) = %s AND YEAR(date) = %s
        """
        spent_result = execute_query(spent_query, (user_id, category, current_month, current_year), fetch_one=True)
        spent = float(spent_result['spent']) if spent_result else 0.0
        
        if spent > budget_amount:
            over_budget_count += 1
        else:
            within_budget_count += 1
    
    total_budgets = len(budget_list)
    
    if over_budget_count == 0:
        return {
            'title': 'Budget Performance',
            'icon': '✅',
            'color': 'green',
            'message': f"Perfect! You're within budget for all {total_budgets} categories this month.",
            'within_budget': within_budget_count,
            'over_budget': over_budget_count
        }
    else:
        return {
            'title': 'Budget Performance',
            'icon': '⚠️',
            'color': 'orange',
            'message': f"You're over budget in {over_budget_count} out of {total_budgets} categories. Review your spending!",
            'within_budget': within_budget_count,
            'over_budget': over_budget_count
        }

def detect_unusual_spending(user_id):
    """Detect unusual spending patterns using standard deviation"""
    # Get last 30 days of daily spending
    thirty_days_ago = datetime.datetime.now() - datetime.timedelta(days=30)
    
    query = """
        SELECT DATE(date) as day, SUM(amount) as daily_total
        FROM transactions
        WHERE user_id = %s AND type = 'expense' AND date >= %s
        GROUP BY DATE(date)
    """
    
    results = execute_query(query, (user_id, thirty_days_ago.strftime('%Y-%m-%d')), fetch=True)
    
    if not results or len(results) < 7:
        return None
    
    daily_amounts = [float(row['daily_total']) for row in results]
    
    # Calculate mean and standard deviation
    mean = sum(daily_amounts) / len(daily_amounts)
    variance = sum((x - mean) ** 2 for x in daily_amounts) / len(daily_amounts)
    std_dev = math.sqrt(variance)
    
    # Find outliers (values more than 2 standard deviations from mean)
    outliers = [x for x in daily_amounts if abs(x - mean) > 2 * std_dev]
    
    if outliers:
        max_outlier = max(outliers)
        return {
            'title': 'Unusual Spending Detected',
            'icon': '🔍',
            'color': 'orange',
            'message': f"You had {len(outliers)} day(s) with unusually high spending (up to ₹{round(max_outlier, 2)}). Check if these were necessary expenses.",
            'outlier_count': len(outliers),
            'max_amount': round(max_outlier, 2)
        }
    else:
        return {
            'title': 'Spending Pattern',
            'icon': '✨',
            'color': 'green',
            'message': "Your daily spending pattern is consistent. Great job maintaining discipline!",
            'average_daily': round(mean, 2)
        }

def predict_goal_completion(user_id):
    """Predict goal completion based on current savings rate"""
    # Get active goals
    goals = execute_query(
        "SELECT * FROM goals WHERE user_id = %s AND status = 'active' ORDER BY target_date LIMIT 1",
        (user_id,),
        fetch_one=True
    )
    
    if not goals:
        return None
    
    target_amount = float(goals['target_amount'])
    current_amount = float(goals['current_amount'])
    remaining = target_amount - current_amount
    goal_name = goals['name']
    
    # Calculate average monthly savings
    three_months_ago = datetime.datetime.now() - datetime.timedelta(days=90)
    
    savings_query = """
        SELECT 
            (SELECT COALESCE(SUM(amount), 0) FROM transactions 
             WHERE user_id = %s AND type = 'income' AND date >= %s) -
            (SELECT COALESCE(SUM(amount), 0) FROM transactions 
             WHERE user_id = %s AND type = 'expense' AND date >= %s) as total_savings
    """
    
    savings_result = execute_query(
        savings_query,
        (user_id, three_months_ago.strftime('%Y-%m-%d'), 
         user_id, three_months_ago.strftime('%Y-%m-%d')),
        fetch_one=True
    )
    
    total_savings = float(savings_result['total_savings']) if savings_result else 0.0
    monthly_savings = total_savings / 3
    
    if monthly_savings <= 0:
        return {
            'title': 'Goal Progress Warning',
            'icon': '⚠️',
            'color': 'red',
            'message': f"Your goal '{goal_name}' is at risk! You're not saving enough to reach it. Start saving now!",
            'goal_name': goal_name
        }
    
    months_needed = math.ceil(remaining / monthly_savings) if monthly_savings > 0 else 999
    
    # Compare with target date
    target_date = goals['target_date']
    if isinstance(target_date, str):
        target_date = datetime.datetime.strptime(target_date, '%Y-%m-%d').date()
    
    today = datetime.datetime.now().date()
    months_until_target = ((target_date.year - today.year) * 12 + target_date.month - today.month)
    
    if months_needed <= months_until_target:
        return {
            'title': 'Goal On Track',
            'icon': '🎯',
            'color': 'green',
            'message': f"You're on track to reach your goal '{goal_name}' in {months_needed} months at your current savings rate!",
            'goal_name': goal_name,
            'months_needed': months_needed
        }
    else:
        shortfall = months_needed - months_until_target
        return {
            'title': 'Goal Behind Schedule',
            'icon': '🚀',
            'color': 'orange',
            'message': f"You need to increase your savings by ₹{round((remaining / months_until_target) - monthly_savings, 2)}/month to reach '{goal_name}' on time.",
            'goal_name': goal_name,
            'months_behind': shortfall
        }