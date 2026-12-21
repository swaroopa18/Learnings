class simple_property:
    def __init__(self, func):
        self.func = func
        self.setter_func = None

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        return self.func(instance)

    def __set__(self, instance, value):
        if self.setter_func is None:
            raise AttributeError("Can't set attribute")

        self.setter_func(instance, value)

    def setter(self, func):
        self.setter_func = func
        return self


class BankAccount:
    def __init__(self, balance):
        self.acc_balance = balance

    @simple_property
    def balance(self):
        return self.acc_balance

    @balance.setter
    def balance(self, value):
        if value < 0:
            raise ValueError("Balance cannot be negative")
        self.acc_balance = value


bank_account = BankAccount(10)

print(bank_account.balance)  # 10

bank_account.balance = 100
print(bank_account.balance)  # 100