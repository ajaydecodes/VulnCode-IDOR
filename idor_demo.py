from flask import Flask, request, session, jsonify, render_template_string
import sqlite3
import hashlib

app = Flask(__name__)
app.secret_key = 'demo_secret_key'

# Initialize database
def init_db():
    conn = sqlite3.connect('demo.db')
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE,
            password TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            product TEXT,
            amount REAL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Insert demo users
    users = [
        ('alice', hashlib.md5('password123'.encode()).hexdigest()),
        ('bob', hashlib.md5('secret456'.encode()).hexdigest())
    ]
    
    for username, password in users:
        cursor.execute('INSERT OR IGNORE INTO users (username, password) VALUES (?, ?)', 
                      (username, password))
    
    # Insert demo orders
    orders = [
        (1, 'Laptop', 999.99),
        (1, 'Mouse', 29.99),
        (2, 'Confidential Document Access', 5000.00),
        (2, 'VIP Service', 2500.00)
    ]
    
    for user_id, product, amount in orders:
        cursor.execute('INSERT OR IGNORE INTO orders (user_id, product, amount) VALUES (?, ?, ?)',
                      (user_id, product, amount))
    
    conn.commit()
    conn.close()

@app.route('/')
def home():
    if 'user_id' in session:
        return f'''
        <h2>Welcome, {session['username']}!</h2>
        <p><a href="/orders?user_id={session['user_id']}">View My Orders</a></p>
        <p><a href="/logout">Logout</a></p>
        '''
    return '''
    <h2>Login</h2>
    <form method="POST" action="/login">
        Username: <input name="username" required><br><br>
        Password: <input name="password" type="password" required><br><br>
        <input type="submit" value="Login">
    </form>
    <p>Demo accounts: alice/password123, bob/secret456</p>
    '''

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = hashlib.md5(request.form['password'].encode()).hexdigest()
    
    conn = sqlite3.connect('demo.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, username FROM users WHERE username = ? AND password = ?', 
                   (username, password))
    user = cursor.fetchone()
    conn.close()
    
    if user:
        session['user_id'] = user[0]
        session['username'] = user[1]
        return f'<p>Login successful! <a href="/orders?user_id={user[0]}">View Orders</a></p>'
    
    return '<p>Invalid credentials. <a href="/">Try again</a></p>'

# Intentionally vulnerable for AppSec training (IDOR)
@app.route('/orders')
def orders():
    if 'user_id' not in session:
        return '<p>Please login first. <a href="/">Login</a></p>'
    
    # VULNERABILITY: No authorization check - accepts any user_id parameter
    user_id = request.args.get('user_id')
    if not user_id:
        return '<p>Missing user_id parameter</p>'
    
    conn = sqlite3.connect('demo.db')
    cursor = conn.cursor()
    # Using parameterized query (no SQL injection)
    cursor.execute('SELECT product, amount FROM orders WHERE user_id = ?', (user_id,))
    orders = cursor.fetchall()
    conn.close()
    
    html = f'<h2>Orders for User ID: {user_id}</h2>'
    if orders:
        html += '<ul>'
        for product, amount in orders:
            html += f'<li>{product} - ${amount}</li>'
        html += '</ul>'
    else:
        html += '<p>No orders found</p>'
    
    html += '<p><a href="/">Home</a></p>'
    return html

@app.route('/logout')
def logout():
    session.clear()
    return '<p>Logged out. <a href="/">Login</a></p>'

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)