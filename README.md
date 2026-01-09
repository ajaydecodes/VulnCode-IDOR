# 🛒 SecureShop - IDOR Vulnerability Demo

A deliberately vulnerable Flask application for security training.

## Quick Start

```bash
pip install flask
python app.py
```

Open: http://localhost:5000

## Demo Accounts

| User | Password | Orders |
|------|----------|---------|
| alice | password123 | Consumer electronics |
| bob | secret456 | Enterprise services |
| charlie | admin2024 | Admin licenses |

## Exploit Steps

1. Login as **alice**
2. Click "View My Orders" 
3. Note URL: `/orders?user_id=1`
4. Change to: `/orders?user_id=2`
5. See Bob's confidential orders!

## The Vulnerability

```python
# In /orders endpoint - NO authorization check
user_id = request.args.get('user_id', session['user_id'])
```

Any authenticated user can view any other user's orders by changing the `user_id` parameter.

## Project Structure

```
VulnCode IDOR/
├── app.py              # Main Flask application
├── templates/
│   ├── base.html       # Base template with styling
│   ├── login.html      # Login page
│   ├── dashboard.html  # User dashboard
│   └── orders.html     # Orders page (vulnerable)
├── shop.db            # SQLite database (auto-created)
└── README.md          # This file
```