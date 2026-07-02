from backend.db_helper import execute_query
import datetime

# Valid email domains list
VALID_DOMAINS = [
    'gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com',
    'icloud.com', 'protonmail.com', 'mail.com',
    'edu', 'ac.in', 'edu.in', 'ac.uk', 'edu.au'
]

def is_valid_email_domain(email):
    """Validate email domain against whitelist"""
    if '@' not in email:
        return False
    
    domain = email.split('@')[1].lower()
    
    # Check exact match or if ends with educational domains
    for valid_domain in VALID_DOMAINS:
        if domain == valid_domain or domain.endswith('.' + valid_domain):
            return True
    
    return False

def validate_password(password):
    """Validate password: at least 1 uppercase, 1 lowercase, 1 number"""
    if len(password) < 6:
        return False, 'Password must be at least 6 characters!'
    
    has_upper = False
    has_lower = False
    has_digit = False
    
    for char in password:
        if char.isupper():
            has_upper = True
        elif char.islower():
            has_lower = True
        elif char.isdigit():
            has_digit = True
    
    if not has_upper:
        return False, 'Password must contain at least one uppercase letter!'
    if not has_lower:
        return False, 'Password must contain at least one lowercase letter!'
    if not has_digit:
        return False, 'Password must contain at least one number!'
    
    return True, None

def signup_user(data):
    """Register new user with email domain validation"""
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')  # Plain password
    name = data.get('name', '').strip()
    
    # Validation
    if not email or not password or not name:
        return {'success': False, 'message': 'All fields are required!'}
    
    # Validate name length
    if len(name) < 4:
        return {'success': False, 'message': 'Name must be at least 4 characters!'}
    
    if not is_valid_email_domain(email):
        return {
            'success': False, 
            'message': 'Invalid email domain! Please use Gmail, Yahoo, Outlook, or Educational email.'
        }
    
    # Validate password strength
    is_valid, error_msg = validate_password(password)
    if not is_valid:
        return {'success': False, 'message': error_msg}
    
    # Check if email already exists
    existing_user = execute_query(
        "SELECT id FROM users WHERE email = %s",
        (email,),
        fetch_one=True
    )
    
    if existing_user:
        return {'success': False, 'message': 'Email already registered!'}
    
    # Insert new user with plain password (EXACTLY as user typed)
    created_at = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    user_id = execute_query(
        "INSERT INTO users (name, email, password, created_at) VALUES (%s, %s, %s, %s)",
        (name, email, password, created_at)  # Direct password storage
    )
    
    if user_id:
        return {
            'success': True, 
            'message': 'Account created successfully! Please login.',
            'user_id': user_id
        }
    else:
        return {'success': False, 'message': 'Registration failed. Please try again.'}

def login_user(data, session_obj):
    """Authenticate user and create session"""
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')  # Plain password
    
    if not email or not password:
        return {'success': False, 'message': 'Email and password required!'}
    
    # Fetch user from database
    user = execute_query(
        "SELECT id, name, email, password FROM users WHERE email = %s",
        (email,),
        fetch_one=True
    )
    
    if not user:
        return {'success': False, 'message': 'Invalid email or password!'}
    
    # Direct password comparison (plain text)
    if user['password'] != password:
        return {'success': False, 'message': 'Invalid email or password!'}
    
    # Create session
    session_obj['user_id'] = user['id']
    session_obj['user_name'] = user['name']
    session_obj['user_email'] = user['email']
    
    return {
        'success': True,
        'message': 'Login successful!',
        'user': {
            'id': user['id'],
            'name': user['name'],
            'email': user['email']
        }
    }

def logout_user(session_obj):
    """Clear user session"""
    session_obj.clear()
    return True

def validate_session(session_obj):
    """Check if user is logged in"""
    return 'user_id' in session_obj

def get_current_user(session_obj):
    """Get current logged in user details"""
    if validate_session(session_obj):
        return {
            'id': session_obj.get('user_id'),
            'name': session_obj.get('user_name'),
            'email': session_obj.get('user_email')
        }
    return None