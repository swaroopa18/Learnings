"""Vending machine LLD - State pattern - Python 3.9+"""
from __future__ import annotations

import threading
from abc import ABC, abstractmethod
from collections import Counter
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional


# ===================== Errors / money =====================
class VendingError(Exception):
    pass


class Coin(Enum):
    ONE = 1
    TWO = 2
    FIVE = 5
    TEN = 10
    TWENTY = 20


# ===================== Domain =====================
@dataclass(frozen=True)
class Product:
    code: str
    name: str
    price: int


@dataclass(frozen=True)
class Dispensed:
    product: Product
    change: List[Coin]


class Inventory:
    def __init__(self):
        self._products: Dict[str, Product] = {}
        self._stock: Dict[str, int] = {}

    def add(self, product: Product, qty: int) -> None:
        self._products[product.code] = product
        self._stock[product.code] = self._stock.get(product.code, 0) + qty

    def get(self, code: str) -> Product:
        if code not in self._products:
            raise VendingError(f"Unknown product code: {code}")
        return self._products[code]

    def in_stock(self, code: str) -> bool:
        return self._stock.get(code, 0) > 0

    def take(self, code: str) -> Product:
        if not self.in_stock(code):
            raise VendingError(f"{self.get(code).name} is sold out")
        self._stock[code] -= 1
        return self._products[code]


class CashRegister:
    """Coins the machine owns; used to make change."""
    def __init__(self, coins: Optional[Dict[Coin, int]] = None):
        self.coins: Counter = Counter(coins or {})

    def add(self, coins: List[Coin]) -> None:
        self.coins.update(coins)

    def remove(self, coins: List[Coin]) -> None:
        self.coins.subtract(coins)

    def make_change(self, amount: int, extra: List[Coin]) -> Optional[List[Coin]]:
        """Greedy, largest coin first, from register + the customer's own coins.
        Greedy is exact for canonical denominations like these (1,2,5,10,20).
        Returns None if exact change is impossible."""
        pool = self.coins + Counter(extra)
        change: List[Coin] = []
        for coin in sorted(Coin, key=lambda c: -c.value):
            while amount >= coin.value and pool[coin] > 0:
                change.append(coin)
                pool[coin] -= 1
                amount -= coin.value
        return change if amount == 0 else None


# ===================== State pattern =====================
class VendingState(ABC):
    @abstractmethod
    def insert_coin(self, m: "VendingMachine", coin: Coin) -> None: ...
    @abstractmethod
    def select_product(self, m: "VendingMachine", code: str) -> Dispensed: ...
    @abstractmethod
    def cancel(self, m: "VendingMachine") -> List[Coin]: ...

    @property
    def name(self) -> str:
        return type(self).__name__.replace("State", "")


class IdleState(VendingState):
    def insert_coin(self, m, coin):
        m._escrow.append(coin)
        m._set_state(HasMoneyState())

    def select_product(self, m, code):
        raise VendingError("Insert money first")

    def cancel(self, m):
        return []


class HasMoneyState(VendingState):
    def insert_coin(self, m, coin):
        m._escrow.append(coin)

    def select_product(self, m, code):
        product = m.inventory.get(code)
        if not m.inventory.in_stock(code):
            raise VendingError(f"{product.name} is sold out")
        if m.balance < product.price:
            raise VendingError(f"Need {product.price - m.balance} more for {product.name}")
        change = m.register.make_change(m.balance - product.price, m._escrow)
        if change is None:
            raise VendingError("Exact change required: cannot make change, cancel or insert more")
        m._set_state(DispensingState())
        return m._dispense(product, change)       # returns machine to Idle when done

    def cancel(self, m):
        refund, m._escrow = list(m._escrow), []   # refund exactly what was inserted
        m._set_state(IdleState())
        return refund


class DispensingState(VendingState):
    """Transient: the machine is mechanically busy, so every input is rejected."""
    def insert_coin(self, m, coin): raise VendingError("Dispensing, please wait")
    def select_product(self, m, code): raise VendingError("Dispensing, please wait")
    def cancel(self, m): raise VendingError("Dispensing, please wait")


class OutOfServiceState(VendingState):
    def insert_coin(self, m, coin): raise VendingError("Out of service")
    def select_product(self, m, code): raise VendingError("Out of service")
    def cancel(self, m): raise VendingError("Out of service")


# ===================== Context =====================
class VendingMachine:
    def __init__(self, inventory: Inventory, register: CashRegister):
        self.inventory = inventory
        self.register = register
        self._escrow: List[Coin] = []             # customer coins, not yet ours
        self._state: VendingState = IdleState()
        self._lock = threading.RLock()

    @property
    def balance(self) -> int:
        return sum(c.value for c in self._escrow)

    @property
    def state_name(self) -> str:
        return self._state.name

    # ---- customer API: delegate to the current state ----
    def insert_coin(self, coin: Coin) -> None:
        with self._lock:
            self._state.insert_coin(self, coin)

    def select_product(self, code: str) -> Dispensed:
        with self._lock:
            return self._state.select_product(self, code)

    def cancel(self) -> List[Coin]:
        with self._lock:
            return self._state.cancel(self)

    # ---- admin API ----
    def restock(self, product: Product, qty: int) -> None:
        with self._lock:
            self.inventory.add(product, qty)

    def set_out_of_service(self) -> List[Coin]:
        with self._lock:
            refund = self._state.cancel(self) if isinstance(self._state, HasMoneyState) else []
            self._set_state(OutOfServiceState())
            return refund

    def set_in_service(self) -> None:
        with self._lock:
            self._set_state(IdleState())

    # ---- internals ----
    def _set_state(self, state: VendingState) -> None:
        self._state = state

    def _dispense(self, product: Product, change: List[Coin]) -> Dispensed:
        self.register.add(self._escrow)           # payment accepted
        self._escrow = []
        self.register.remove(change)              # change leaves the machine
        self.inventory.take(product.code)
        self._set_state(IdleState())
        return Dispensed(product, change)


# ===================== Demo =====================
def show(coins: List[Coin]) -> List[int]:
    return [c.value for c in coins]


if __name__ == "__main__":
    coke, chips, gum = Product("A1", "Coke", 25), Product("A2", "Chips", 15), Product("B1", "Gum", 5)
    inv = Inventory()
    inv.add(coke, 5); inv.add(chips, 5); inv.add(gum, 1)
    vm = VendingMachine(inv, CashRegister({Coin.ONE: 5, Coin.TWO: 5, Coin.FIVE: 5, Coin.TEN: 5}))

    print("state:", vm.state_name)
    try: vm.select_product("A1")
    except VendingError as e: print("Expected:", e)

    vm.insert_coin(Coin.TWENTY); vm.insert_coin(Coin.TEN)
    print("state:", vm.state_name, "| balance:", vm.balance)
    out = vm.select_product("A1")
    print(f"got {out.product.name}, change {show(out.change)} | state: {vm.state_name}")

    vm.insert_coin(Coin.TEN)
    print("cancel refund:", show(vm.cancel()))

    vm.insert_coin(Coin.FIVE); vm.select_product("B1")
    vm.insert_coin(Coin.FIVE)
    try: vm.select_product("B1")
    except VendingError as e: print("Expected:", e)
    vm.cancel()

    print("-- exact change case: empty register --")
    vm2 = VendingMachine(Inventory(), CashRegister())
    vm2.restock(chips, 1)
    vm2.insert_coin(Coin.TWENTY)
    try: vm2.select_product("A2")                 # 20 - 15 = 5 change, none available
    except VendingError as e: print("Expected:", e)
    print("refund:", show(vm2.cancel()))

    print("-- out of service --")
    vm.insert_coin(Coin.TEN)
    print("refund on shutdown:", show(vm.set_out_of_service()), "| state:", vm.state_name)
    try: vm.insert_coin(Coin.TEN)
    except VendingError as e: print("Expected:", e)
    vm.set_in_service(); print("state:", vm.state_name)
