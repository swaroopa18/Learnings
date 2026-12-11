"""Online bookstore LLD - Python 3.9+"""
from __future__ import annotations

import bisect
import re
import threading
import uuid
from abc import ABC, abstractmethod
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Set


# ===================== Errors / enums =====================
class BookstoreError(Exception):
    pass


class OutOfStockError(BookstoreError):
    pass


class OrderStatus(Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    PAYMENT_FAILED = "PAYMENT_FAILED"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"

    def can_move_to(self, nxt: "OrderStatus") -> bool:
        allowed = {
            OrderStatus.PENDING: {OrderStatus.PAID, OrderStatus.PAYMENT_FAILED},
            OrderStatus.PAID: {OrderStatus.SHIPPED, OrderStatus.CANCELLED},
            OrderStatus.SHIPPED: {OrderStatus.DELIVERED},
        }
        return nxt in allowed.get(self, set())


# ===================== 1. Entities & relationships =====================
@dataclass(frozen=True)
class Book:
    isbn: str
    title: str
    authors: List[str]
    subject: str
    price_cents: int


class Cart:
    def __init__(self):
        self._items: Dict[str, int] = {}          # isbn -> qty

    def add(self, isbn: str, qty: int = 1) -> None:
        if qty <= 0:
            raise BookstoreError("Quantity must be positive")
        self._items[isbn] = self._items.get(isbn, 0) + qty

    def remove(self, isbn: str) -> None:
        self._items.pop(isbn, None)

    def items(self) -> Dict[str, int]:
        return dict(self._items)

    def clear(self) -> None:
        self._items.clear()


class Patron:
    def __init__(self, patron_id: str, name: str, email: str, address: str):
        self.patron_id, self.name, self.email, self.address = patron_id, name, email, address
        self.cart = Cart()
        self.orders: List["Order"] = []


@dataclass(frozen=True)
class OrderLine:
    isbn: str
    title: str
    qty: int
    unit_price_cents: int            # price snapshot: later price changes don't affect the order

    @property
    def total_cents(self) -> int:
        return self.qty * self.unit_price_cents


class Order:
    def __init__(self, patron: Patron, lines: List[OrderLine]):
        self.order_id = str(uuid.uuid4())[:8]
        self.patron = patron
        self.lines = lines
        self.status = OrderStatus.PENDING
        self.payment_ref: Optional[str] = None
        self.tracking_no: Optional[str] = None
        self.failure_reason: Optional[str] = None

    @property
    def total_cents(self) -> int:
        return sum(l.total_cents for l in self.lines)

    def quantities(self) -> Dict[str, int]:
        return {l.isbn: l.qty for l in self.lines}

    def move_to(self, nxt: OrderStatus) -> None:
        if not self.status.can_move_to(nxt):
            raise BookstoreError(f"Order {self.order_id}: cannot go {self.status.name} -> {nxt.name}")
        self.status = nxt


# ===================== 2. Search: inverted index =====================
_TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> List[str]:
    return _TOKEN.findall(text.lower())


class SearchIndex:
    """field -> token -> {isbn}. Lookup is O(1) per token (hash), prefix lookup is
    O(log T + k) via a sorted token list + bisect, and multi-word queries intersect
    posting sets smallest-first. Indexing a book costs O(tokens)."""
    FIELDS = ("title", "author", "subject")

    def __init__(self):
        self._postings: Dict[str, Dict[str, Set[str]]] = {f: defaultdict(set) for f in self.FIELDS}
        self._sorted: Dict[str, List[str]] = {f: [] for f in self.FIELDS}
        self._books: Dict[str, Book] = {}
        self._lock = threading.RLock()

    def add(self, book: Book) -> None:
        with self._lock:
            self._books[book.isbn] = book
            values = {"title": book.title, "author": " ".join(book.authors), "subject": book.subject}
            for f, text in values.items():
                for tok in set(tokenize(text)):
                    if tok not in self._postings[f]:
                        bisect.insort(self._sorted[f], tok)
                    self._postings[f][tok].add(book.isbn)

    def get(self, isbn: str) -> Book:
        if isbn not in self._books:
            raise BookstoreError(f"Unknown ISBN: {isbn}")
        return self._books[isbn]

    def _match(self, field_name: str, token: str) -> Set[str]:
        """All ISBNs where some token in `field_name` starts with `token` (prefix match)."""
        toks = self._sorted[field_name]
        i = bisect.bisect_left(toks, token)
        hits: Set[str] = set()
        while i < len(toks) and toks[i].startswith(token):
            hits |= self._postings[field_name][toks[i]]
            i += 1
        return hits

    def search(self, text: str = "", *, title: str = "", author: str = "", subject: str = "") -> List[Book]:
        """`text` matches across all fields; title/author/subject narrow by one field.
        Every word must match (AND); a free-text word may match in any field (OR across fields)."""
        with self._lock:
            sets: List[Set[str]] = []
            for tok in tokenize(text):
                sets.append(set().union(*(self._match(f, tok) for f in self.FIELDS)))
            for f, value in (("title", title), ("author", author), ("subject", subject)):
                for tok in tokenize(value):
                    sets.append(self._match(f, tok))
            if not sets:
                return []
            sets.sort(key=len)                       # intersect smallest first
            result = set.intersection(*sets)
            return sorted((self._books[i] for i in result), key=lambda b: b.title)


# ===================== 3. Inventory (reserve -> commit/release) =====================
class InventoryListener(ABC):
    @abstractmethod
    def on_low_stock(self, isbn: str, available: int) -> None: ...


class Inventory:
    """on_hand = physical copies. reserved = held for unpaid orders.
    available = on_hand - reserved, so two customers can never buy the last copy."""

    def __init__(self, reorder_threshold: int = 2, listeners: Optional[List[InventoryListener]] = None):
        self.reorder_threshold = reorder_threshold
        self._on_hand: Dict[str, int] = defaultdict(int)
        self._reserved: Dict[str, int] = defaultdict(int)
        self._listeners = listeners or []
        self._lock = threading.Lock()

    def available(self, isbn: str) -> int:
        with self._lock:
            return self._on_hand[isbn] - self._reserved[isbn]

    def restock(self, isbn: str, qty: int) -> None:
        with self._lock:
            self._on_hand[isbn] += qty

    def reserve_all(self, items: Dict[str, int]) -> None:
        """All-or-nothing: either every line is held, or nothing changes."""
        with self._lock:
            short = [i for i, q in items.items() if self._on_hand[i] - self._reserved[i] < q]
            if short:
                raise OutOfStockError(f"Insufficient stock for: {', '.join(short)}")
            for i, q in items.items():
                self._reserved[i] += q

    def release(self, items: Dict[str, int]) -> None:            # payment failed / order cancelled pre-commit
        with self._lock:
            for i, q in items.items():
                self._reserved[i] -= q

    def commit(self, items: Dict[str, int]) -> None:             # payment succeeded: copies leave the shelf
        low = []
        with self._lock:
            for i, q in items.items():
                self._reserved[i] -= q
                self._on_hand[i] -= q
                if self._on_hand[i] - self._reserved[i] <= self.reorder_threshold:
                    low.append((i, self._on_hand[i] - self._reserved[i]))
        for isbn, avail in low:                                  # notify outside the lock
            for l in self._listeners:
                l.on_low_stock(isbn, avail)


class PurchaseOrderService(InventoryListener):
    """Automatic restocking: raises one purchase order per low-stock title until it arrives."""
    def __init__(self, inventory_getter, reorder_qty: int = 20):
        self._inventory = inventory_getter
        self.reorder_qty = reorder_qty
        self.pending: Dict[str, int] = {}

    def on_low_stock(self, isbn: str, available: int) -> None:
        if isbn not in self.pending:                             # de-duplicate
            self.pending[isbn] = self.reorder_qty

    def receive_delivery(self, isbn: str) -> None:               # supplier delivered
        qty = self.pending.pop(isbn)
        self._inventory().restock(isbn, qty)


# ===================== 4. Payment & fulfillment =====================
@dataclass(frozen=True)
class PaymentResult:
    success: bool
    reference: Optional[str] = None
    error: Optional[str] = None


class PaymentMethod(ABC):
    @abstractmethod
    def charge(self, amount_cents: int, order_id: str) -> PaymentResult: ...
    @abstractmethod
    def refund(self, reference: str, amount_cents: int) -> None: ...


class CardPayment(PaymentMethod):
    def __init__(self, limit_cents: int):
        self.limit_cents = limit_cents

    def charge(self, amount_cents, order_id):
        if amount_cents > self.limit_cents:
            return PaymentResult(False, error="Card declined: limit exceeded")
        return PaymentResult(True, reference=f"CARD-{order_id}")

    def refund(self, reference, amount_cents):
        pass                                                      # gateway call in real life


class WalletPayment(PaymentMethod):
    def __init__(self, balance_cents: int):
        self.balance_cents = balance_cents

    def charge(self, amount_cents, order_id):
        if amount_cents > self.balance_cents:
            return PaymentResult(False, error="Insufficient wallet balance")
        self.balance_cents -= amount_cents
        return PaymentResult(True, reference=f"WAL-{order_id}")

    def refund(self, reference, amount_cents):
        self.balance_cents += amount_cents


class FulfillmentService:
    def ship(self, order: Order) -> str:
        return f"TRK-{order.order_id.upper()}"                    # carrier integration stub


# ===================== Facade: ties everything together =====================
class BookstoreService:
    def __init__(self, index: SearchIndex, inventory: Inventory, fulfillment: FulfillmentService):
        self.index, self.inventory, self.fulfillment = index, inventory, fulfillment
        self._orders: Dict[str, Order] = {}
        self._payments: Dict[str, PaymentMethod] = {}

    def add_book(self, book: Book, qty: int) -> None:
        self.index.add(book)
        self.inventory.restock(book.isbn, qty)

    def search(self, *args, **kwargs) -> List[Book]:
        return self.index.search(*args, **kwargs)

    def place_order(self, patron: Patron, payment: PaymentMethod) -> Order:
        items = patron.cart.items()
        if not items:
            raise BookstoreError("Cart is empty")
        lines = [OrderLine(i, (b := self.index.get(i)).title, q, b.price_cents) for i, q in items.items()]
        order = Order(patron, lines)

        self.inventory.reserve_all(order.quantities())            # 1. hold stock (raises if short)
        result = payment.charge(order.total_cents, order.order_id)   # 2. take payment
        if not result.success:
            self.inventory.release(order.quantities())            #    undo the hold
            order.failure_reason = result.error
            order.move_to(OrderStatus.PAYMENT_FAILED)
        else:
            self.inventory.commit(order.quantities())             # 3. copies leave the shelf
            order.payment_ref = result.reference
            order.move_to(OrderStatus.PAID)
            self._payments[order.order_id] = payment
            patron.cart.clear()
        self._orders[order.order_id] = order
        patron.orders.append(order)
        return order

    def ship(self, order_id: str) -> Order:
        order = self._get(order_id)
        order.move_to(OrderStatus.SHIPPED)
        order.tracking_no = self.fulfillment.ship(order)
        return order

    def deliver(self, order_id: str) -> Order:
        order = self._get(order_id)
        order.move_to(OrderStatus.DELIVERED)
        return order

    def cancel(self, order_id: str) -> Order:
        order = self._get(order_id)
        order.move_to(OrderStatus.CANCELLED)                      # only legal from PAID
        self._payments[order_id].refund(order.payment_ref, order.total_cents)
        for isbn, qty in order.quantities().items():
            self.inventory.restock(isbn, qty)                     # copies go back on the shelf
        return order

    def _get(self, order_id: str) -> Order:
        if order_id not in self._orders:
            raise BookstoreError(f"Unknown order: {order_id}")
        return self._orders[order_id]


# ===================== Demo =====================
if __name__ == "__main__":
    store_ref: Dict[str, BookstoreService] = {}
    po = PurchaseOrderService(lambda: store_ref["s"].inventory)
    store = BookstoreService(SearchIndex(), Inventory(reorder_threshold=2, listeners=[po]), FulfillmentService())
    store_ref["s"] = store

    store.add_book(Book("111", "Clean Code", ["Robert Martin"], "Programming", 3500), 5)
    store.add_book(Book("222", "Clean Architecture", ["Robert Martin"], "Software Design", 4000), 3)
    store.add_book(Book("333", "Dune", ["Frank Herbert"], "Science Fiction", 1800), 10)

    print("--- Search ---")
    print("author=martin      :", [b.title for b in store.search(author="martin")])
    print("text='clean arch'  :", [b.title for b in store.search("clean arch")])      # prefix + AND
    print("text='herbert sci' :", [b.title for b in store.search("herbert sci")])     # across fields
    print("subject='program'  :", [b.title for b in store.search(subject="program")])

    ana = Patron("P1", "Ana", "ana@x.com", "Hyderabad")

    print("--- Order: success ---")
    ana.cart.add("111", 3)
    o1 = store.place_order(ana, CardPayment(limit_cents=50_000))
    print(o1.status.name, "| total:", o1.total_cents, "| avail 111:", store.inventory.available("111"),
          "| pending POs:", po.pending)                            # 5 - 3 = 2 <= threshold -> reorder

    print("--- Order: out of stock (no partial hold) ---")
    ana.cart.add("333", 1)                                       # available
    ana.cart.add("111", 5)                                       # only 2 left -> whole order refused
    try:
        store.place_order(ana, CardPayment(50_000))
    except OutOfStockError as e:
        print("Expected:", e, "| avail 333 unchanged:", store.inventory.available("333"))
    for isbn in ("111", "333"): ana.cart.remove(isbn)

    print("--- Order: payment fails -> stock released ---")
    ana.cart.add("222", 2)
    o2 = store.place_order(ana, WalletPayment(balance_cents=100))
    print(o2.status.name, "|", o2.failure_reason, "| avail 222:", store.inventory.available("222"))

    print("--- Fulfillment & cancel rules ---")
    store.ship(o1.order_id); print("shipped:", o1.tracking_no)
    try:
        store.cancel(o1.order_id)
    except BookstoreError as e:
        print("Expected:", e)
    store.deliver(o1.order_id); print("status:", o1.status.name)

    ana.cart.remove("222"); ana.cart.add("333", 2)               # failed order left items in the cart
    o3 = store.place_order(ana, WalletPayment(10_000))
    store.cancel(o3.order_id)
    print("cancelled:", o3.status.name, "| avail 333 restored:", store.inventory.available("333"))

    print("--- Restock ---")
    po.receive_delivery("111")
    print("avail 111 after supplier delivery:", store.inventory.available("111"))
