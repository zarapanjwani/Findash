from backend.db_helper import execute_query
import datetime
import math

def add_goal(user_id, data):
    """Add new financial goal"""
    name = data.get('name', '').strip()
    target_amount = data.get('target_amount', 0)
    current_amount = data.get('current_amount', 0)
    target_date = data.get('target_date', '')
    description = data.get('description', '').strip()
    
    # Validation
    if not name:
        return {'success': False, 'message': 'Goal name is required!'}
    
    try:
        target_amount = float(target_amount)
        if target_amount <= 0:
            return {'success': False, 'message': 'Target amount must be greater than 0!'}
    except (ValueError, TypeError):
        return {'success': False, 'message': 'Invalid target amount!'}
    
    try:
        current_amount = float(current_amount)
        if current_amount < 0:
            return {'success': False, 'message': 'Current amount cannot be negative!'}
    except (ValueError, TypeError):
        return {'success': False, 'message': 'Invalid current amount!'}
    
    # Validate target date
    try:
        goal_date = datetime.datetime.strptime(target_date, '%Y-%m-%d').date()
        today = datetime.datetime.now().date()
        
        if goal_date <= today:
            return {'success': False, 'message': 'Target date must be in the future!'}
    except ValueError:
        return {'success': False, 'message': 'Invalid date format! Use YYYY-MM-DD'}
    
    # Calculate progress
    progress = (current_amount / target_amount * 100) if target_amount > 0 else 0
    status = 'completed' if progress >= 100 else 'active'
    
    created_at = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Insert goal
    goal_id = execute_query(
        """INSERT INTO goals (user_id, name, target_amount, current_amount, target_date, 
           description, progress, status, created_at) 
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        (user_id, name, target_amount, current_amount, target_date, description, 
         progress, status, created_at)
    )
    
    if goal_id:
        return {
            'success': True,
            'message': 'Goal added successfully!',
            'goal_id': goal_id
        }
    else:
        return {'success': False, 'message': 'Failed to add goal!'}

def get_goals(user_id, status_filter=None):
    """Get all goals for user"""
    query = "SELECT * FROM goals WHERE user_id = %s"
    params = [user_id]
    
    if status_filter:
        query += " AND status = %s"
        params.append(status_filter)
    
    query += " ORDER BY target_date ASC"
    
    goals = execute_query(query, tuple(params), fetch=True)
    
    # Calculate additional info for each goal
    if goals:
        for goal in goals:
            goal['target_amount'] = float(goal['target_amount'])
            goal['current_amount'] = float(goal['current_amount'])
            goal['progress'] = float(goal['progress'])
            goal['remaining'] = goal['target_amount'] - goal['current_amount']
            
            # Calculate days remaining
            target_date = goal['target_date']
            if isinstance(target_date, str):
                target_date = datetime.datetime.strptime(target_date, '%Y-%m-%d').date()
            
            today = datetime.datetime.now().date()
            days_remaining = (target_date - today).days
            goal['days_remaining'] = days_remaining
            
            # Calculate required monthly savings
            if days_remaining > 0:
                months_remaining = max(1, days_remaining / 30)
                goal['monthly_required'] = goal['remaining'] / months_remaining
            else:
                goal['monthly_required'] = goal['remaining']
    
    return {
        'success': True,
        'goals': goals or [],
        'count': len(goals) if goals else 0
    }

def update_goal_progress(user_id, goal_id, data):
    """Update goal progress"""
    # Verify goal belongs to user
    existing = execute_query(
        "SELECT id, target_amount FROM goals WHERE id = %s AND user_id = %s",
        (goal_id, user_id),
        fetch_one=True
    )
    
    if not existing:
        return {'success': False, 'message': 'Goal not found!'}
    
    current_amount = data.get('current_amount', 0)
    
    try:
        current_amount = float(current_amount)
        if current_amount < 0:
            return {'success': False, 'message': 'Amount cannot be negative!'}
    except (ValueError, TypeError):
        return {'success': False, 'message': 'Invalid amount!'}
    
    # Calculate new progress
    target_amount = float(existing['target_amount'])
    progress = (current_amount / target_amount * 100) if target_amount > 0 else 0
    status = 'completed' if progress >= 100 else 'active'
    
    # Update goal
    result = execute_query(
        "UPDATE goals SET current_amount = %s, progress = %s, status = %s WHERE id = %s AND user_id = %s",
        (current_amount, progress, status, goal_id, user_id)
    )
    
    if result is not None:
        return {
            'success': True,
            'message': 'Goal progress updated!',
            'progress': round(progress, 2),
            'status': status
        }
    else:
        return {'success': False, 'message': 'Failed to update goal!'}

def delete_goal(user_id, goal_id):
    """Delete a goal"""
    # Verify goal belongs to user
    existing = execute_query(
        "SELECT id FROM goals WHERE id = %s AND user_id = %s",
        (goal_id, user_id),
        fetch_one=True
    )
    
    if not existing:
        return {'success': False, 'message': 'Goal not found!'}
    
    # Delete goal
    result = execute_query(
        "DELETE FROM goals WHERE id = %s AND user_id = %s",
        (goal_id, user_id)
    )
    
    if result is not None:
        return {'success': True, 'message': 'Goal deleted successfully!'}
    else:
        return {'success': False, 'message': 'Failed to delete goal!'}

def get_goal_statistics(user_id):
    """Get statistics about user's goals"""
    # Total goals
    total_query = "SELECT COUNT(*) as count FROM goals WHERE user_id = %s"
    total_result = execute_query(total_query, (user_id,), fetch_one=True)
    total_goals = total_result['count'] if total_result else 0
    
    # Active goals
    active_query = "SELECT COUNT(*) as count FROM goals WHERE user_id = %s AND status = 'active'"
    active_result = execute_query(active_query, (user_id,), fetch_one=True)
    active_goals = active_result['count'] if active_result else 0
    
    # Completed goals
    completed_query = "SELECT COUNT(*) as count FROM goals WHERE user_id = %s AND status = 'completed'"
    completed_result = execute_query(completed_query, (user_id,), fetch_one=True)
    completed_goals = completed_result['count'] if completed_result else 0
    
    # Total target amount
    target_query = """
        SELECT COALESCE(SUM(target_amount), 0) as total 
        FROM goals WHERE user_id = %s AND status = 'active'
    """
    target_result = execute_query(target_query, (user_id,), fetch_one=True)
    total_target = float(target_result['total']) if target_result else 0.0
    
    # Total current amount
    current_query = """
        SELECT COALESCE(SUM(current_amount), 0) as total 
        FROM goals WHERE user_id = %s AND status = 'active'
    """
    current_result = execute_query(current_query, (user_id,), fetch_one=True)
    total_current = float(current_result['total']) if current_result else 0.0
    
    # Overall progress
    overall_progress = (total_current / total_target * 100) if total_target > 0 else 0
    
    return {
        'success': True,
        'total_goals': total_goals,
        'active_goals': active_goals,
        'completed_goals': completed_goals,
        'total_target': round(total_target, 2),
        'total_current': round(total_current, 2),
        'overall_progress': round(overall_progress, 2)
    }

def calculate_goal_forecast(user_id, goal_id):
    """Forecast goal completion based on current savings rate"""
    # Get goal details
    goal = execute_query(
        "SELECT * FROM goals WHERE id = %s AND user_id = %s",
        (goal_id, user_id),
        fetch_one=True
    )
    
    if not goal:
        return {'success': False, 'message': 'Goal not found!'}
    
    target_amount = float(goal['target_amount'])
    current_amount = float(goal['current_amount'])
    remaining = target_amount - current_amount
    
    # Calculate average monthly savings from last 3 months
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
    monthly_savings = total_savings / 3  # Average over 3 months
    
    # Calculate months needed
    if monthly_savings > 0:
        months_needed = math.ceil(remaining / monthly_savings)
        forecast_date = datetime.datetime.now() + datetime.timedelta(days=months_needed * 30)
        
        # Compare with target date
        target_date = goal['target_date']
        if isinstance(target_date, str):
            target_date = datetime.datetime.strptime(target_date, '%Y-%m-%d').date()
        
        on_track = forecast_date.date() <= target_date
        
        return {
            'success': True,
            'monthly_savings': round(monthly_savings, 2),
            'months_needed': months_needed,
            'forecast_date': forecast_date.strftime('%Y-%m-%d'),
            'on_track': on_track
        }
    else:
        return {
            'success': True,
            'monthly_savings': 0,
            'message': 'No savings detected in last 3 months',
            'on_track': False
        }