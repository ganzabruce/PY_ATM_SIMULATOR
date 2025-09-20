import os
import json
import hashlib
from datetime import datetime

# File to store user data and transaction logs
USER_FILE = "users.txt"  # File to save user account details
TRANSACTION_FILE = "transaction_logs.txt"  # File to save transaction logs

# Initialize the users dictionary to hold user data
users = {}

# Load user data from file if it exists
if os.path.exists(USER_FILE):
    with open(USER_FILE, "r") as file:
        users = json.load(file)

# Save user data to file
def save_users():
    """Save the current state of users to the USER_FILE."""
    with open(USER_FILE, "w") as file:
        json.dump(users, file)

# Ensure transaction log file exists
if not os.path.exists(TRANSACTION_FILE):
    with open(TRANSACTION_FILE, "w") as file:
        pass

# Helper function to hash passwords
def hash_password(password):
    """
    Hash a password using SHA-256.
    Args:
        password (str): The plain text password.
    Returns:
        str: The hashed password.
    """
    return hashlib.sha256(password.encode()).hexdigest()

# Signup function to create a new user account
def signup():
    """Allows a new user to create an account."""
    print("\n--- SIGNUP ---")
    username = input("Enter a username: ")
    if username in users:
        print("Username already exists. Try a different one.")
        return
    password = input("Enter a password: ")
    hashed_password = hash_password(password)  # Hash the password for storage
    balance = 0  # Initial balance for new users
    users[username] = {"password": hashed_password, "balance": balance, "attempts": 0, "locked": False}
    save_users()  # Save the new user to file
    print("Account created successfully!")

# Login function to authenticate a user
def login():
    """Allows a user to log into their account."""
    print("\n--- LOGIN ---")
    username = input("Enter your username: ")
    if username not in users:
        print("Username not found.")
        return None
    user = users[username]
    if user["locked"]:
        print("Your account is locked. You cannot access the ATM system.")
        return None
    # Allow up to 3 login attempts
    for _ in range(3):
        password = input("Enter your password: ")
        hashed_password = hash_password(password)  # Hash the input password for comparison
        if hashed_password == user["password"]:
            print("Login successful!")
            return username
        print("Incorrect password. Try again.")
    # Lock account after 3 failed attempts
    user["locked"] = True
    save_users()  # Update locked status in file
    print("Account locked due to 3 failed login attempts.")
    return None

# Log transactions with timestamps
def log_transaction(username, action, amount=None):
    """
    Log a user's transaction to the transaction log file.
    Args:
        username (str): The username of the account.
        action (str): The type of transaction (e.g., "Deposit", "Withdraw").
        amount (float, optional): The amount of the transaction.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")  # Current timestamp
    with open(TRANSACTION_FILE, "a") as file:
        if amount is not None:
            file.write(f"{timestamp} - {username}: {action} - {amount:.2f}\n")
        else:
            file.write(f"{timestamp} - {username}: {action}\n")

# Function for ATM operations
def atm_operations(username):
    """Provide a menu of ATM operations for the logged-in user."""
    user = users[username]
    while True:
        print("\n--- ATM OPERATIONS ---")
        print("1. Check Balance")
        print("2. Withdraw")
        print("3. Deposit")
        print("4. View Transaction History")
        print("5. Exit")
        choice = input("Select an option: ")
        
        if choice == "1":
            # Display the current balance formatted to 2 decimal places
            print(f"Your balance is: {user['balance']:.2f}")

        elif choice == "2":
            # Withdrawal with specific allowed amounts
            print("You can withdraw specific amounts: 2000, 4000, 5000, 10000, 20000")
            print("Enter withdrawal amount:")
            amount = int(input("2000, 4000, 5000, 10000, 20000: "))
            if amount in [2000, 4000, 5000, 10000, 20000]:
                if user['balance'] >= amount:
                    user['balance'] -= amount  # Deduct amount from balance
                    print(f"Withdrawal successful! New balance: {user['balance']:.2f}")
                    log_transaction(username, "Withdraw", amount)  # Log the transaction
                    save_users()  # Update balance in file
                else:
                    print("Insufficient balance.")
            else:
                print("Invalid amount. Choose from the allowed values.")

        elif choice == "3":
            # Deposit money into the account
            amount = int(input("Enter deposit amount: "))
            if amount > 0:
                user['balance'] += amount  # Add amount to balance
                print(f"Deposit successful! New balance: {user['balance']:.2f}")
                log_transaction(username, "Deposit", amount)  # Log the transaction
                save_users()  # Update balance in file
            else:
                print("Invalid deposit amount.")

        elif choice == "4":
            # View transaction history
            print("\n--- TRANSACTION HISTORY ---")
            if os.path.exists(TRANSACTION_FILE):
                with open(TRANSACTION_FILE, "r") as file:
                    logs = file.readlines()
                # Filter logs for the current user
                user_logs = [log for log in logs if log.split(" - ")[1].startswith(username)]
                if user_logs: 
                    print("".join(user_logs))
                else:
                    print("No transaction history found.")
            else:
                print("No transaction history found.")

        elif choice == "5":
            # Exit the ATM system
            print("Exiting ATM. Thank you!")
            break

        else:
            print("Invalid option. Try again.")

# Main ATM Program
def main():
    """Entry point for the ATM system."""
    while True:
        print("\n--- ATM SYSTEM ---")
        print("1. Signup")
        print("2. Login")
        print("3. Exit")
        choice = input("Select an option: ")
        
        if choice == "1":
            signup()  # Create a new account
        elif choice == "2":
            username = login()  # Log in to an existing account
            if username:
                atm_operations(username)  # Proceed to ATM operations if login is successful
        elif choice == "3":
            # Exit the program
            print("Goodbye!")
            break
        else:
            print("Invalid option. Try again.")

# Run the main program if executed as a script
if __name__ == "__main__":
    main()
