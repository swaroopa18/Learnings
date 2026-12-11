"""Library management system LLD - Python 3.9+"""
from __future__ import annotations

import math
import threading
import uuid
from abc import ABC, abstractmethod
from collections import defaultdict, deque
from datetime import datetime, timedelta
from enum import Enum
from typing import Callable, Deque, Dict, List, Optional


# ===================== Enums / errors =====================
class ItemStatus(Enum):
    AVAILABLE = "AVAILABLE"
    LOANED = "LOANED"
    RESERVED = "RESERVED"   # on hold for the first member in the reservation queue
    LOST = "LOST"


class LibraryError(Exception):
    pass


# ===================== Domain =====================
class Book:
    """A title (metadata). Physical copies are BookItems."""
    def __init__(self, isbn: str, title: str, authors: List[str], subject: str):
        self.isbn, self.title, self.authors, self.subject = isbn, title, authors, subject


class BookItem:
    """One physical copy, identified by barcode."""
    def __init__(self, barcode: str, book: Book):
        self.barcode = barcode
        self.book = book
        self.status = ItemStatus.AVAILABLE
        self.held_for: Optional[str] = None   # member id when RESERVED


class Member:
    MAX_LOANS = 5

    def __init__(self, member_id: str, name: str):
        self.member_id = member_id
        self.name = name
        self.active_loans: List["Loan"] = []
        self.fines_due = 0.0


class Loan:
    LOAN_DAYS = 14
    MAX_RENEWALS = 2

    def __init__(self, item: BookItem, member: Member, borrowed_at: datetime):
        self.loan_id = str(uuid.uuid4())[:8]
        self.item = item
        self.member = member
        self.borrowed_at = borrowed_at
        self.due_date = borrowed_at + timedelta(days=self.LOAN_DAYS)
        self.returned_at: Optional[datetime] = None
        self.renewals = 0
        self.fine = 0.0


class Reservation:
    def __init__(self, member: Member, isbn: str, created_at: datetime):
        self.member = member
        self.isbn = isbn
        self.created_at = created_at


# ===================== Catalog (search) =====================
class Catalog:
    def __init__(self):
        self._books: Dict[str, Book] = {}
        self._items: Dict[str, BookItem] = {}
        self._by_isbn: Dict[str, List[BookItem]] = defaultdict(list)

    def add_book(self, book: Book) -> None:
        self._books[book.isbn] = book

    def add_item(self, barcode: str, isbn: str) -> BookItem:
        item = BookItem(barcode, self._books[isbn])
        self._items[barcode] = item
        self._by_isbn[isbn].append(item)
        return item

    def item(self, barcode: str) -> BookItem:
        if barcode not in self._items:
            raise LibraryError(f"Unknown book copy: {barcode}")
        return self._items[barcode]

    def copies(self, isbn: str) -> List[BookItem]:
        return self._by_isbn[isbn]

    def search_title(self, text: str) -> List[Book]:
        return [b for b in self._books.values() if text.lower() in b.title.lower()]

    def search_author(self, text: str) -> List[Book]:
        return [b for b in self._books.values() if any(text.lower() in a.lower() for a in b.authors)]

    def search_subject(self, text: str) -> List[Book]:
        return [b for b in self._books.values() if text.lower() in b.subject.lower()]


# ===================== Strategy / Observer =====================
class FinePolicy(ABC):
    @abstractmethod
    def fine(self, due: datetime, returned: datetime) -> float: ...


class PerDayFinePolicy(FinePolicy):
    def __init__(self, per_day: float = 1.0):
        self.per_day = per_day

    def fine(self, due, returned):
        if returned <= due:
            return 0.0
        return math.ceil((returned - due).total_seconds() / 86400) * self.per_day


class LibraryListener(ABC):
    @abstractmethod
    def on_event(self, event: str, member: Member, item: Optional[BookItem]) -> None: ...


class NotificationService(LibraryListener):
    """Stand-in for email/SMS; records messages so they can be inspected."""
    def __init__(self):
        self.messages: List[str] = []

    def on_event(self, event, member, item):
        title = item.book.title if item else ""
        self.messages.append(f"[{event}] {member.name}: {title}")


# ===================== Service =====================
class LibraryService:
    def __init__(self, catalog: Catalog, fine_policy: FinePolicy = None,
                 listeners: List[LibraryListener] = None,
                 clock: Callable[[], datetime] = datetime.now):
        self.catalog = catalog
        self._fines = fine_policy or PerDayFinePolicy()
        self._listeners = listeners or []
        self._clock = clock
        self._members: Dict[str, Member] = {}
        self._loans: Dict[str, Loan] = {}                       # barcode -> active loan
        self._reservations: Dict[str, Deque[Reservation]] = defaultdict(deque)  # isbn -> FIFO
        self._lock = threading.RLock()   # one lock keeps checkout/return/reserve consistent

    def register(self, member: Member) -> None:
        self._members[member.member_id] = member

    def checkout(self, member_id: str, barcode: str) -> Loan:
        with self._lock:
            member, item = self._member(member_id), self.catalog.item(barcode)
            if member.fines_due > 0:
                raise LibraryError(f"{member.name} has unpaid fines: {member.fines_due}")
            if len(member.active_loans) >= Member.MAX_LOANS:
                raise LibraryError(f"{member.name} reached the limit of {Member.MAX_LOANS} loans")

            if item.status == ItemStatus.RESERVED:
                if item.held_for != member_id:
                    raise LibraryError("This copy is on hold for another member")
                self._drop_reservation(member_id, item.book.isbn)
            elif item.status != ItemStatus.AVAILABLE:
                raise LibraryError(f"Copy {barcode} is {item.status.name}")

            item.status, item.held_for = ItemStatus.LOANED, None
            loan = Loan(item, member, self._clock())
            self._loans[barcode] = loan
            member.active_loans.append(loan)
            self._notify("CHECKED_OUT", member, item)
            return loan

    def return_item(self, barcode: str) -> float:
        """Returns the fine charged (0 if on time)."""
        with self._lock:
            loan = self._loans.pop(barcode, None)
            if loan is None:
                raise LibraryError(f"Copy {barcode} is not on loan")
            loan.returned_at = self._clock()
            loan.fine = self._fines.fine(loan.due_date, loan.returned_at)
            loan.member.fines_due += loan.fine
            loan.member.active_loans.remove(loan)
            self._notify("RETURNED", loan.member, loan.item)
            self._release(loan.item)
            return loan.fine

    def renew(self, barcode: str) -> Loan:
        with self._lock:
            loan = self._loans.get(barcode)
            if loan is None:
                raise LibraryError(f"Copy {barcode} is not on loan")
            if loan.renewals >= Loan.MAX_RENEWALS:
                raise LibraryError("Renewal limit reached")
            if self._clock() > loan.due_date:
                raise LibraryError("Overdue loans cannot be renewed")
            if self._reservations[loan.item.book.isbn]:
                raise LibraryError("Cannot renew: another member has reserved this title")
            loan.due_date += timedelta(days=Loan.LOAN_DAYS)
            loan.renewals += 1
            return loan

    def reserve(self, member_id: str, isbn: str) -> Reservation:
        with self._lock:
            member = self._member(member_id)
            copies = self.catalog.copies(isbn)
            if not copies:
                raise LibraryError(f"No copies of {isbn} in the library")
            if any(c.status == ItemStatus.AVAILABLE for c in copies):
                raise LibraryError("A copy is available now; check it out instead")
            if any(r.member.member_id == member_id for r in self._reservations[isbn]):
                raise LibraryError("Already reserved by this member")
            res = Reservation(member, isbn, self._clock())
            self._reservations[isbn].append(res)
            return res

    def pay_fine(self, member_id: str, amount: float) -> float:
        with self._lock:
            member = self._member(member_id)
            member.fines_due = max(0.0, member.fines_due - amount)
            return member.fines_due

    # ---------- internals ----------
    def _release(self, item: BookItem) -> None:
        """Copy came back: hand it to the first waiting member, else shelve it."""
        queue = self._reservations[item.book.isbn]
        if queue:
            nxt = queue.popleft()
            item.status, item.held_for = ItemStatus.RESERVED, nxt.member.member_id
            queue.appendleft(nxt)        # stays queued until they actually check out
            self._notify("RESERVATION_READY", nxt.member, item)
        else:
            item.status = ItemStatus.AVAILABLE

    def _drop_reservation(self, member_id: str, isbn: str) -> None:
        q = self._reservations[isbn]
        for r in list(q):
            if r.member.member_id == member_id:
                q.remove(r)
                return

    def _member(self, member_id: str) -> Member:
        if member_id not in self._members:
            raise LibraryError(f"Unknown member: {member_id}")
        return self._members[member_id]

    def _notify(self, event: str, member: Member, item: Optional[BookItem]) -> None:
        for l in self._listeners:
            l.on_event(event, member, item)


# ===================== Demo =====================
if __name__ == "__main__":
    now = [datetime(2026, 12, 1, 10, 0)]
    cat = Catalog()
    cat.add_book(Book("111", "Clean Code", ["Robert Martin"], "Programming"))
    cat.add_item("CC-1", "111")                       # only one copy

    notes = NotificationService()
    lib = LibraryService(cat, listeners=[notes], clock=lambda: now[0])
    ana, raj = Member("M1", "Ana"), Member("M2", "Raj")
    lib.register(ana); lib.register(raj)

    print("search:", [b.title for b in cat.search_author("martin")])

    lib.checkout("M1", "CC-1")
    try:
        lib.checkout("M2", "CC-1")
    except LibraryError as e:
        print("Expected:", e)

    lib.reserve("M2", "111")                          # Raj queues for it
    try:
        lib.renew("CC-1")
    except LibraryError as e:
        print("Expected:", e)

    now[0] += timedelta(days=17)                      # 3 days late
    fine = lib.return_item("CC-1")
    print("fine:", fine, "| copy status:", cat.item("CC-1").status.name)   # RESERVED for Raj

    try:
        lib.checkout("M1", "CC-1")
    except LibraryError as e:
        print("Expected:", e)

    try:
        lib.checkout("M1", "CC-1")
    except LibraryError:
        pass
    lib.pay_fine("M1", 3.0)
    lib.checkout("M2", "CC-1")                        # Raj collects his hold
    print("Raj loans:", len(raj.active_loans), "| ana fines:", ana.fines_due)
    print("notifications:", *notes.messages, sep="\n  ")
