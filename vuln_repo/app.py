# app.py
import os
import subprocess

def process_data(user_input):
    # 1. FORMATTING ISSUE: Messy spacing (PEP8 violation)
    x = { 'a':1,'b' : 2 } 
    
    # 2. ANTI-PATTERN: Using 'print' instead of logging
    print(f"Processing: {user_input}") 

    # 3. SECURITY VULNERABILITY: Shell=True (Command Injection)
    # This is a custom rule target: "Always disable shell in subprocess"
    subprocess.call("ls " + user_input, shell=True) 

    # 4. LINTING ISSUE: Unused variable
    unused_var = "I am never used"

    return True

if __name__ == "__main__":
    process_data("test")