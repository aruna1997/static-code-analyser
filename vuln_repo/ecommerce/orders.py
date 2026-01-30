import hashlib
import sqlite3

# USE CASE 1: Anti-Pattern - Hardcoded sensitive data & Weak Hashing
# API_KEY = "sk_test_4eC39HqLyjWDarjtT1zdp7dc"

def save_user_password(password):
    # USE CASE 2: Security - MD5 is broken. Should be Argon2/Bcrypt.
    hashed = hashlib.md5(password.encode()).hexdigest()

    # USE CASE 3: Linting/Anti-pattern - SQL Injection & Unclosed Connection
    db = sqlite3.connect("users.db")
    cursor = db.cursor()
    query = f"INSERT INTO users (pwd) VALUES ('{hashed}')" # Vulnerable to injection
    cursor.execute(query)
    db.commit()
    # Note: db.close() is missing (Resource Leak)

# USE CASE 4: Logic/Formatting - Nested Complexity & Inefficient Loops
def process_refunds(refund_list):
    for i in range(len(refund_list)):
        for j in range(len(refund_list[i]['items'])):
            if refund_list[i]['items'][j]['status'] == "pending":
                if refund_list[i]['items'][j]['amount'] > 0:
                    # Formatting: Deep nesting is an anti-pattern (Arrow code)
                    print("Processing refund for " + str(refund_list[i]['id']))
