class InsufficientBalance(Exception):
    """Raised when a withdrawal exceeds the available balance."""

class BankAccount:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def __str__(self):
        return f"{self.owner}'s account: ₹{self.balance}"

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit must be positive")
        self.balance += amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal must be positive")
        if amount > self.balance:
            raise InsufficientBalance("Insufficient balance")
        self.balance -= amount

bank_account = BankAccount( 'swaroopa', 100)
bank_account.deposit(300)
bank_account.withdraw(400)
print(bank_account)
try:
  bank_account.withdraw(1000) 
except InsufficientBalance as e:
  print(e)

try:
  bank_account.deposit(-300)
except ValueError as e:
  print(e)

