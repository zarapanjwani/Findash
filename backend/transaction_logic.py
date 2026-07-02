from backend.db_helper import execute_query
import datetime

def validate_transaction_date(date_str):
    """Validate that transaction date is not in future"""
    try:
        trans_date = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
        today = datetime.datetime.now().date()
        
        if trans_date > today:
            return False, "Transaction date cannot be in the future!"
        
        return True, None
    except ValueError:
        return False, "Invalid date format! Use YYYY-MM-DD"

def add_transaction(user_id, data):
    """Add new transaction with validation"""
    trans_type = data.get('type', '').lower()
    category = data.get('category', '').strip()
    amount = data.get('amount', 0)
    description = data.get('description', '').strip()
    date = data.get('date', '')
    
    # Validation
    if trans_type not in ['income', 'expense']:
        return {'success': False, 'message': 'Type must be income or expense!'}
    
    if not category:
        return {'success': False, 'message': 'Category is required!'}
    
    try:
        amount = float(amount)
        if amount <= 0:
            return {'success': False, 'message': 'Amount must be greater than 0!'}
    except (ValueError, TypeError):
        return {'success': False, 'message': 'Invalid amount!'}
    
    # Validate date
    is_valid, error_msg = validate_transaction_date(date)
    if not is_valid:
        return {'success': False, 'message': error_msg}
    
    # Insert transaction
    created_at = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    trans_id = execute_query(
        """INSERT INTO transactions (user_id, type, category, amount, description, date, created_at) 
           VALUES (%s, %s, %s, %s, %s, %s, %s)""",
        (user_id, trans_type, category, amount, description, date, created_at)
    )
    
    if trans_id:
        return {
            'success': True,
            'message': 'Transaction added successfully!',
            'transaction_id': trans_id
        }
    else:
        return {'success': False, 'message': 'Failed to add transaction!'}

def get_transactions(user_id, filters=None):
    """Get all transactions with optional filters"""
    query = "SELECT * FROM transactions WHERE user_id = %s"
    params = [user_id]
    
    if filters:
        if filters.get('type'):
            query += " AND type = %s"
            params.append(filters['type'])
        
        if filters.get('category'):
            query += " AND category = %s"
            params.append(filters['category'])
        
        if filters.get('start_date'):
            query += " AND date >= %s"
            params.append(filters['start_date'])
        
        if filters.get('end_date'):
            query += " AND date <= %s"
            params.append(filters['end_date'])
    
    query += " ORDER BY date DESC, id DESC"
    
    transactions = execute_query(query, tuple(params), fetch=True)
    
    return {
        'success': True,
        'transactions': transactions or [],
        'count': len(transactions) if transactions else 0
    }

def update_transaction(user_id, trans_id, data):
    """Update existing transaction"""
    # Verify transaction belongs to user
    existing = execute_query(
        "SELECT id FROM transactions WHERE id = %s AND user_id = %s",
        (trans_id, user_id),
        fetch_one=True
    )
    
    if not existing:
        return {'success': False, 'message': 'Transaction not found!'}
    
    # Validate new data
    trans_type = data.get('type', '').lower()
    category = data.get('category', '').strip()
    amount = data.get('amount', 0)
    description = data.get('description', '').strip()
    date = data.get('date', '')
    
    if trans_type not in ['income', 'expense']:
        return {'success': False, 'message': 'Invalid transaction type!'}
    
    try:
        amount = float(amount)
        if amount <= 0:
            return {'success': False, 'message': 'Amount must be greater than 0!'}
    except (ValueError, TypeError):
        return {'success': False, 'message': 'Invalid amount!'}
    
    # Validate date
    is_valid, error_msg = validate_transaction_date(date)
    if not is_valid:
        return {'success': False, 'message': error_msg}
    
    # Update transaction
    result = execute_query(
        """UPDATE transactions 
           SET type = %s, category = %s, amount = %s, description = %s, date = %s 
           WHERE id = %s AND user_id = %s""",
        (trans_type, category, amount, description, date, trans_id, user_id)
    )
    
    if result is not None:
        return {'success': True, 'message': 'Transaction updated successfully!'}
    else:
        return {'success': False, 'message': 'Failed to update transaction!'}

def delete_transaction(user_id, trans_id):
    """Delete transaction"""
    # Verify transaction belongs to user
    existing = execute_query(
        "SELECT id FROM transactions WHERE id = %s AND user_id = %s",
        (trans_id, user_id),
        fetch_one=True
    )
    
    if not existing:
        return {'success': False, 'message': 'Transaction not found!'}
    
    # Delete transaction
    result = execute_query(
        "DELETE FROM transactions WHERE id = %s AND user_id = %s",
        (trans_id, user_id)
    )
    
    if result is not None:
        return {'success': True, 'message': 'Transaction deleted successfully!'}
    else:
        return {'success': False, 'message': 'Failed to delete transaction!'}

def get_categories_by_type(user_id, trans_type):
    """Get unique categories for a transaction type"""
    query = """
        SELECT DISTINCT category 
        FROM transactions 
        WHERE user_id = %s AND type = %s 
        ORDER BY category
    """
    result = execute_query(query, (user_id, trans_type), fetch=True)
    
    if result:
        return {'success': True, 'categories': [row['category'] for row in result]}
    else:
        return {'success': True, 'categories': []}