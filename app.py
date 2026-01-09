from flask import Flask, request, session, redirect, url_for, render_template
import sqlite3
import hashlib
import os

app = Flask(__name__)
app.secret_key = 'vuln_demo_key_2024'

def init_db():
    conn = sqlite3.connect('shop.db')
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE,
        password TEXT,
        email TEXT
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        product TEXT,
        price REAL,
        date TEXT,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    users = [
        ('alice', hashlib.md5('password123'.encode()).hexdigest(), 'alice@company.com'),
        ('bob', hashlib.md5('secret456'.encode()).hexdigest(), 'bob@company.com'),
        ('charlie', hashlib.md5('admin2024'.encode()).hexdigest(), 'charlie@company.com')
    ]
    
    for username, password, email in users:
        c.execute('INSERT OR IGNORE INTO users (username, password, email) VALUES (?, ?, ?)', 
                 (username, password, email))
    
    orders = [
        (1, 'MacBook Pro 16"', 2499.99, '2024-01-15'),
        (1, 'iPhone 15', 999.99, '2024-01-20'),
        (2, 'Confidential Server Access', 15000.00, '2024-01-18'),
        (2, 'Enterprise Security Audit', 25000.00, '2024-01-22'),
        (3, 'Admin Dashboard License', 5000.00, '2024-01-10'),
        (3, 'Premium Support Package', 12000.00, '2024-01-25')
    ]
    
    for user_id, product, price, date in orders:
        c.execute('INSERT OR IGNORE INTO orders (user_id, product, price, date) VALUES (?, ?, ?, ?)',
                 (user_id, product, price, date))
    
    conn.commit()
    conn.close()

@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = hashlib.md5(request.form['password'].encode()).hexdigest()
    
    conn = sqlite3.connect('shop.db')
    c = conn.cursor()
    c.execute('SELECT id, username, email FROM users WHERE username = ? AND password = ?', 
              (username, password))
    user = c.fetchone()
    conn.close()
    
    if user:
        session['user_id'] = user[0]
        session['username'] = user[1]
        session['email'] = user[2]
        return redirect(url_for('dashboard'))
    
    return render_template('login.html', error='Invalid credentials')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('home'))
    return render_template('dashboard.html')

@app.route('/orders')
def orders():
    if 'user_id' not in session:
        return redirect(url_for('home'))
    
    user_id = request.args.get('user_id', session['user_id'])
    # rest of code...
    
    conn = sqlite3.connect('shop.db')
    c = conn.cursor()
    c.execute('SELECT product, price, date FROM orders WHERE user_id = ?', (user_id,))
    orders = c.fetchall()
    
    c.execute('SELECT username FROM users WHERE id = ?', (user_id,))
    owner = c.fetchone()
    conn.close()
    
    return render_template('orders.html', orders=orders, 
                         owner=owner[0] if owner else 'Unknown', 
                         user_id=user_id)


# @app.route('/ordersbyid/<int:user_id>')
# def orders(user_id):
#     if 'user_id' not in session:
#         return redirect(url_for('home'))
    
#     # Intentionally vulnerable - no authorization check
#     user_id = request.args.get('user_id', session['user_id'])
    
#     conn = sqlite3.connect('shop.db')
#     c = conn.cursor()
#     c.execute('SELECT product, price, date FROM orders WHERE user_id = ?', (user_id,))
#     orders = c.fetchall()
    
#     c.execute('SELECT username FROM users WHERE id = ?', (user_id,))
#     owner = c.fetchone()
#     conn.close()
    
#     return render_template('orders.html', orders=orders, 
#                          owner=owner[0] if owner else 'Unknown', 
#                          user_id=user_id)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)