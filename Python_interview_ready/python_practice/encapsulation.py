class InsufficientBalance(Exception):
    """Raised when a withdrawal exceeds the available balance."""


class BankAccount:
    def __init__(self, owner, balance=0):
        if balance < 0:
            raise ValueError("Opening balance cannot be negative")
        self._owner = owner
        self._balance = balance
        self._transactions = []

    def __str__(self):
        return f"{self._owner}'s account: ₹{self._balance}"

    @property
    def owner(self):
        return self._owner

    @property
    def balance(self):
        return self._balance

    @property
    def transactions(self):
        return self._transactions.copy()

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit must be positive")
        self._balance += amount
        self._transactions.append(("credit", amount))

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal must be positive")
        if amount > self._balance:
            raise InsufficientBalance("Insufficient balance")
        self._balance -= amount
        self._transactions.append(("debit", amount))