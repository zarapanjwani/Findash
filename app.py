from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from backend import auth_logic, dashboard_logic, transaction_logic, budget_logic, analytics_logic, goals_logic, insights_logic
from backend.db_helper import init_database
import os

app = Flask(__name__ , template_folder="templates")
app.secret_key = 'findash_secret_key_2024_super_secure'  # Change this in production

# Initialize database connection on startup
with app.app_context():
    init_database()
    print("✅ Database connected successfully!")

# ==================== MAIN ROUTES ====================

@app.route('/')
def index():
    """Landing page - Index.html"""
    # If user is already logged in, redirect to dashboard
    if auth_logic.validate_session(session):
        return redirect(url_for('dashboard'))
    # Otherwise show landing page
    return render_template('index.html')

# ==================== AUTHENTICATION ROUTES ====================

@app.route('/login')
def login():
    """Login page"""
    if auth_logic.validate_session(session):
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/register')
def register():
    """Registration page"""
    if auth_logic.validate_session(session):
        return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/api/signup', methods=['POST'])
def signup():
    """Handle user registration"""
    data = request.get_json()
    result = auth_logic.signup_user(data)
    return jsonify(result)

@app.route('/api/login', methods=['POST'])
def api_login():
    """Handle user login"""
    data = request.get_json()
    result = auth_logic.login_user(data, session)
    return jsonify(result)

@app.route('/api/logout', methods=['POST'])
def logout():
    """Handle user logout"""
    auth_logic.logout_user(session)
    return jsonify({'success': True, 'message': 'Logged out successfully!'})

# ==================== PROTECTED ROUTES ====================

def login_required(f):
    """Decorator to protect routes"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not auth_logic.validate_session(session):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard page"""
    return render_template('dashboard.html')

@app.route('/transactions')
@login_required
def transactions():
    """Transactions page"""
    return render_template('transaction.html')

@app.route('/budget')
@login_required
def budget():
    """Budget page"""
    return render_template('budget.html')

@app.route('/analytics')
@login_required
def analytics():
    """Analytics page"""
    return render_template('analytics.html')

@app.route('/goals')
@login_required
def goals():
    """Goals page"""
    return render_template('goals.html')

@app.route('/insights')
@login_required
def insights():
    """Insights page"""
    return render_template('insights.html')

# ==================== DASHBOARD API ====================

@app.route('/api/dashboard', methods=['GET'])
@login_required
def api_dashboard():
    """Get dashboard data"""
    user_id = session.get('user_id')
    result = dashboard_logic.get_dashboard_data(user_id)
    return jsonify(result)

# ==================== TRANSACTIONS API ====================

@app.route('/api/transactions', methods=['GET', 'POST'])
@login_required
def api_transactions():
    """Get all transactions or add new transaction"""
    user_id = session.get('user_id')
    
    if request.method == 'GET':
        result = transaction_logic.get_transactions(user_id)
        return jsonify(result)
    
    elif request.method == 'POST':
        data = request.get_json()
        result = transaction_logic.add_transaction(user_id, data)
        return jsonify(result)

@app.route('/api/transactions/<int:trans_id>', methods=['PUT', 'DELETE'])
@login_required
def api_transaction_detail(trans_id):
    """Update or delete a transaction"""
    user_id = session.get('user_id')
    
    if request.method == 'PUT':
        data = request.get_json()
        result = transaction_logic.update_transaction(user_id, trans_id, data)
        return jsonify(result)
    
    elif request.method == 'DELETE':
        result = transaction_logic.delete_transaction(user_id, trans_id)
        return jsonify(result)

# ==================== BUDGET API ====================

@app.route('/api/budgets', methods=['GET', 'POST'])
@login_required
def api_budgets():
    """Get budgets or set new budget"""
    user_id = session.get('user_id')
    
    if request.method == 'GET':
        result = budget_logic.get_budgets(user_id)
        return jsonify(result)
    
    elif request.method == 'POST':
        data = request.get_json()
        result = budget_logic.set_budget(user_id, data)
        return jsonify(result)

@app.route('/api/budget-status', methods=['GET'])
@login_required
def api_budget_status():
    """Get budget vs actual spending status"""
    user_id = session.get('user_id')
    result = budget_logic.calculate_budget_status(user_id)
    return jsonify(result)

# ==================== ANALYTICS API ====================

@app.route('/api/analytics/expense-chart', methods=['GET'])
@login_required
def api_expense_chart():
    """Get expense breakdown chart data"""
    user_id = session.get('user_id')
    result = analytics_logic.generate_expense_chart(user_id)
    return jsonify(result)

@app.route('/api/analytics/income-chart', methods=['GET'])
@login_required
def api_income_chart():
    """Get income breakdown chart data"""
    user_id = session.get('user_id')
    result = analytics_logic.generate_income_chart(user_id)
    return jsonify(result)

@app.route('/api/analytics/monthly-trend', methods=['GET'])
@login_required
def api_monthly_trend():
    """Get monthly income vs expense trend"""
    user_id = session.get('user_id')
    result = analytics_logic.generate_monthly_trend(user_id)
    return jsonify(result)

@app.route('/api/analytics/health-score', methods=['GET'])
@login_required
def api_health_score():
    """Get financial health score"""
    user_id = session.get('user_id')
    result = analytics_logic.calculate_financial_health_score(user_id)
    return jsonify(result)

# ==================== GOALS API ====================

@app.route('/api/goals', methods=['GET', 'POST'])
@login_required
def api_goals():
    """Get all goals or add new goal"""
    user_id = session.get('user_id')
    
    if request.method == 'GET':
        result = goals_logic.get_goals(user_id)
        return jsonify(result)
    
    elif request.method == 'POST':
        data = request.get_json()
        result = goals_logic.add_goal(user_id, data)
        return jsonify(result)

@app.route('/api/goals/<int:goal_id>', methods=['PUT', 'DELETE'])
@login_required
def api_goal_detail(goal_id):
    """Update or delete a goal"""
    user_id = session.get('user_id')
    
    if request.method == 'PUT':
        data = request.get_json()
        result = goals_logic.update_goal_progress(user_id, goal_id, data)
        return jsonify(result)
    
    elif request.method == 'DELETE':
        result = goals_logic.delete_goal(user_id, goal_id)
        return jsonify(result)

# ==================== INSIGHTS API ====================

@app.route('/api/insights', methods=['GET'])
@login_required
def api_insights():
    """Get financial insights"""
    user_id = session.get('user_id')
    result = insights_logic.generate_insights(user_id)
    return jsonify(result)

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return render_template('index.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'success': False, 'message': 'Internal server error!'}), 500

# ==================== RUN SERVER ====================

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    os.makedirs('static/images', exist_ok=True)
    os.makedirs('static/charts', exist_ok=True)
    
    # Run Flask app
    print("\n" + "="*60)
    print("🚀 FinDash Pro - Personal Finance Manager")
    print("="*60)
    print("🏠 Landing Page: http://localhost:5000")
    print("📊 Dashboard: http://localhost:5000/dashboard")
    print("🔐 Login: http://localhost:5000/login")
    print("📝 Register: http://localhost:5000/register")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)