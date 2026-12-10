from functools import total_ordering


class InsufficientBalance(Exception):
    """Raised when a withdrawal exceeds the available balance."""


@total_ordering
class BankAccount:
    _next_id = 1000
    def __init__(self, owner, balance=0):
        if balance < 0:
            raise ValueError("Opening balance cannot be negative")
        self._owner = owner
        self._balance = balance
        self._transactions = []
        self._account_id = BankAccount._next_id
        BankAccount._next_id += 1
        if balance:
            self._transactions.append(("initial", balance))

    # --- representation ---
    def _repr_args(self):
        return (self._owner, self._balance)

    def __repr__(self):
        args = ", ".join(repr(a) for a in self._repr_args())
        return f"{type(self).__name__}({args})"

    def __str__(self):
        return f"{self._owner}'s account: ₹{self._balance}"

    # --- comparison (no __hash__: mutable, so unhashable) ---
    def __eq__(self, other):
        if not isinstance(other, BankAccount):
            return NotImplemented
        return (self.owner, self.balance) == (other.owner, other.balance)

    def __lt__(self, other):
        if not isinstance(other, BankAccount):
            return NotImplemented
        return self.balance < other.balance

    # --- container behavior ---
    def __len__(self):
        return len(self._transactions)

    def __iter__(self):
        return iter(self._transactions)

    def __bool__(self):
        return True

    def __add__(self, other):
        if not isinstance(other, BankAccount):
            return NotImplemented
        return self.balance + other.balance

    # --- properties and behavior ---
    @property
    def account_id(self):
        return self._account_id
    
    @property
    def owner(self):
        return self._owner

    @property
    def balance(self):
        return self._balance

    @property
    def transactions(self):
        return self._transactions.copy()

    @classmethod
    def from_dict(cls, data):
        return cls(**data)

    @staticmethod
    def is_valid_amount(amount):
        return isinstance(amount, (int, float)) and not isinstance(amount, bool) and amount>0

    def deposit(self, amount):
        if not self.is_valid_amount(amount):
            raise ValueError("Deposit must be positive")
        self._balance += amount
        self._transactions.append(("credit", amount))

    def _available(self):
        return self._balance

    def withdraw(self, amount):
        if not self.is_valid_amount(amount):
            raise ValueError("Withdrawal must be positive")
        if amount > self._available():
            raise InsufficientBalance("Insufficient balance")
        self._balance -= amount
        self._transactions.append(("debit", amount))


class SavingsAccount(BankAccount):
    def __init__(self, owner, balance=0, interest_rate=0.05):
        super().__init__(owner, balance)
        self.interest_rate = interest_rate

    def _repr_args(self):
        return super()._repr_args() + (self.interest_rate,)

    def add_interest(self):
        self.deposit(self._balance * self.interest_rate)


class CurrentAccount(BankAccount):
    def __init__(self, owner, balance=0, overdraft_limit=0):
        if overdraft_limit < 0:
            raise ValueError("Overdraft limit cannot be negative")
        super().__init__(owner, balance)
        self.overdraft_limit = overdraft_limit

    def _repr_args(self):
        return super()._repr_args() + (self.overdraft_limit,)

    def _available(self):
        return self._balance + self.overdraft_limit


class Bank:
    def __init__(self, name):
        self.name = name
        self._accounts = {}

    def open_account(self, account):
        if account.account_id in self._accounts:
            raise ValueError(f"Account {account.account_id} already exists")
        self._accounts[account.account_id] = account
        return account

    def get(self, account_id):
        if account_id not in self._accounts:
            raise KeyError(f"Account {account_id} not found")
        return self._accounts[account_id]
    
    def transfer(self, from_id, to_id, amount):
        if from_id == to_id:
            raise ValueError("Cannot transfer to the same account")

        # 1. Look up both accounts BEFORE moving any money
        source = self.get(from_id)
        target = self.get(to_id)

        # 2. Withdraw first (checks amount > 0 and sufficient balance)
        source.withdraw(amount)

        # 3. Deposit into target, rolling back the withdrawal if anything fails
        try:
            target.deposit(amount)
        except Exception:
            source.deposit(amount)
            raise

accounts = [
    BankAccount("A", 500),
    SavingsAccount("B", 5000),
    CurrentAccount("C", 200, 5000),
]

for acc in accounts:
    clone = eval(repr(acc))          # round-trip check
    print(repr(acc), clone == acc)

print(sorted(accounts), max(accounts))
print(accounts[0] + accounts[1], len(accounts[0]))
for kind, amount in accounts[0]:
    print(kind, amount)

try:
    {accounts[0]}
except TypeError as e:
    print("Unhashable:", e)