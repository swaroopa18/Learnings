"""Movie ticket booking LLD - Python 3.9+"""
from __future__ import annotations

import bisect
import threading
import uuid
from abc import ABC, abstractmethod
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from enum import Enum
from typing import Callable, Dict, List, Optional, Set, Tuple


# ===================== Errors / enums =====================
class BookingError(Exception):
    pass


class SeatUnavailableError(BookingError):
    pass


class HoldExpiredError(BookingError):
    pass


class SeatType(Enum):
    REGULAR = 1
    PREMIUM = 2
    RECLINER = 3


class SeatStatus(Enum):
    AVAILABLE = "AVAILABLE"
    HELD = "HELD"        # temporarily locked while the user pays
    BOOKED = "BOOKED"


class BookingStatus(Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"


# ===================== 1. Entities =====================
@dataclass(frozen=True)
class Movie:
    movie_id: str
    title: str
    language: str
    genre: str
    duration_min: int


@dataclass(frozen=True)
class Seat:
    seat_id: str              # e.g. "C4" = row C, number 4
    row: str
    number: int
    type: SeatType


class Screen:
    def __init__(self, screen_id: str, name: str, layout: List[Tuple[str, int, SeatType]]):
        """layout: [(row_letter, seat_count, SeatType), ...] - the physical room, shared by all shows."""
        self.screen_id, self.name = screen_id, name
        self.rows: List[Tuple[str, List[Seat]]] = [
            (r, [Seat(f"{r}{n}", r, n, t) for n in range(1, count + 1)]) for r, count, t in layout]
        self.seats: Dict[str, Seat] = {s.seat_id: s for _, row in self.rows for s in row}


class Theatre:
    def __init__(self, theatre_id: str, name: str, city: str):
        self.theatre_id, self.name, self.city = theatre_id, name, city
        self.screens: List[Screen] = []

    def add_screen(self, screen: Screen) -> None:
        self.screens.append(screen)


@dataclass
class Hold:
    user_id: str
    expires_at: datetime


class Show:
    """A movie on a screen at a time. Owns the per-show seat state, so seat availability
    is isolated per show and each show has its own lock (shows never contend with each other)."""

    def __init__(self, show_id: str, movie: Movie, theatre: Theatre, screen: Screen,
                 start_time: datetime, prices: Dict[SeatType, int]):
        self.show_id, self.movie, self.theatre, self.screen = show_id, movie, theatre, screen
        self.start_time = start_time
        self.prices = prices
        self._status: Dict[str, SeatStatus] = {sid: SeatStatus.AVAILABLE for sid in screen.seats}
        self._holds: Dict[str, Hold] = {}
        self._lock = threading.Lock()

    @property
    def end_time(self) -> datetime:
        return self.start_time + timedelta(minutes=self.movie.duration_min)

    def price_of(self, seat_ids: List[str]) -> int:
        return sum(self.prices[self.screen.seats[s].type] for s in seat_ids)

    def _expire(self, now: datetime) -> None:               # caller holds the lock
        for sid, h in list(self._holds.items()):
            if h.expires_at <= now:
                del self._holds[sid]
                self._status[sid] = SeatStatus.AVAILABLE

    def hold(self, seat_ids: List[str], user_id: str, now: datetime, ttl: timedelta) -> datetime:
        """All-or-nothing: either every seat is held for this user, or none is."""
        with self._lock:
            self._expire(now)
            unknown = [s for s in seat_ids if s not in self.screen.seats]
            if unknown:
                raise BookingError(f"Unknown seats: {unknown}")
            taken = [s for s in seat_ids if self._status[s] != SeatStatus.AVAILABLE]
            if taken:
                raise SeatUnavailableError(f"Seats not available: {taken}")
            expires = now + ttl
            for s in seat_ids:
                self._status[s] = SeatStatus.HELD
                self._holds[s] = Hold(user_id, expires)
            return expires

    def confirm(self, seat_ids: List[str], user_id: str, now: datetime) -> None:
        with self._lock:
            self._expire(now)
            if any(s not in self._holds or self._holds[s].user_id != user_id for s in seat_ids):
                raise HoldExpiredError("Seat hold expired; please select seats again")
            for s in seat_ids:
                del self._holds[s]
                self._status[s] = SeatStatus.BOOKED

    def release(self, seat_ids: List[str], user_id: str) -> None:     # user abandoned checkout
        with self._lock:
            for s in seat_ids:
                h = self._holds.get(s)
                if h and h.user_id == user_id:
                    del self._holds[s]
                    self._status[s] = SeatStatus.AVAILABLE

    def free_booked(self, seat_ids: List[str]) -> None:               # cancellation
        with self._lock:
            for s in seat_ids:
                self._status[s] = SeatStatus.AVAILABLE

    def statuses(self, now: datetime) -> Dict[str, SeatStatus]:
        with self._lock:
            self._expire(now)
            return dict(self._status)


# ===================== Catalog (search indexes) =====================
class Catalog:
    """Dict indexes for O(1) lookup by city/movie; shows kept sorted by start time with bisect."""
    SCREEN_BUFFER = timedelta(minutes=20)       # cleaning time between shows

    def __init__(self):
        self.movies: Dict[str, Movie] = {}
        self.theatres: Dict[str, Theatre] = {}
        self.shows: Dict[str, Show] = {}
        self._movies_by_city: Dict[str, Set[str]] = defaultdict(set)
        self._shows_by_city_movie: Dict[Tuple[str, str], List[Tuple[datetime, str]]] = defaultdict(list)
        self._shows_by_screen: Dict[str, List[Show]] = defaultdict(list)

    def add_movie(self, m: Movie) -> None:
        self.movies[m.movie_id] = m

    def add_theatre(self, t: Theatre) -> None:
        self.theatres[t.theatre_id] = t

    def add_show(self, show: Show) -> None:
        for other in self._shows_by_screen[show.screen.screen_id]:       # no double-booked screens
            if show.start_time < other.end_time + self.SCREEN_BUFFER and \
               other.start_time < show.end_time + self.SCREEN_BUFFER:
                raise BookingError(f"{show.screen.name} is busy at that time")
        city = show.theatre.city.lower()
        self.shows[show.show_id] = show
        self._shows_by_screen[show.screen.screen_id].append(show)
        self._movies_by_city[city].add(show.movie.movie_id)
        bisect.insort(self._shows_by_city_movie[(city, show.movie.movie_id)], (show.start_time, show.show_id))

    def shows_for(self, city: str, movie_id: str, now: datetime, on_date: Optional[date] = None) -> List[Show]:
        entries = self._shows_by_city_movie[(city.lower(), movie_id)]
        i = bisect.bisect_right(entries, (now, "\uffff"))                # skip shows already started
        result = [self.shows[sid] for _, sid in entries[i:]]
        return [s for s in result if on_date is None or s.start_time.date() == on_date]

    def search_movies(self, city: str, now: datetime, query: str = "",
                      genre: Optional[str] = None, language: Optional[str] = None) -> List[Movie]:
        out = []
        for mid in self._movies_by_city[city.lower()]:
            m = self.movies[mid]
            if query and query.lower() not in m.title.lower():
                continue
            if genre and m.genre.lower() != genre.lower():
                continue
            if language and m.language.lower() != language.lower():
                continue
            if self.shows_for(city, mid, now):                            # must have an upcoming show
                out.append(m)
        return sorted(out, key=lambda m: m.title)


# ===================== Strategies: payment & refund =====================
@dataclass(frozen=True)
class PaymentResult:
    success: bool
    reference: Optional[str] = None
    error: Optional[str] = None


class PaymentMethod(ABC):
    @abstractmethod
    def charge(self, amount: int, booking_id: str) -> PaymentResult: ...
    @abstractmethod
    def refund(self, reference: str, amount: int) -> None: ...


class CardPayment(PaymentMethod):
    def __init__(self, limit: int):
        self.limit = limit

    def charge(self, amount, booking_id):
        if amount > self.limit:
            return PaymentResult(False, error="Card declined")
        return PaymentResult(True, reference=f"PAY-{booking_id}")

    def refund(self, reference, amount):
        pass


class RefundPolicy(ABC):
    @abstractmethod
    def refund_percent(self, time_to_show: timedelta) -> Optional[int]:
        """Percent refunded, or None if cancellation is not allowed."""


class TieredRefundPolicy(RefundPolicy):
    def refund_percent(self, time_to_show):
        if time_to_show >= timedelta(hours=24): return 100
        if time_to_show >= timedelta(hours=2):  return 50
        return None


# ===================== Booking =====================
class Booking:
    def __init__(self, user_id: str, show: Show, seat_ids: List[str], amount: int,
                 created_at: datetime, hold_expires_at: datetime):
        self.booking_id = str(uuid.uuid4())[:8]
        self.user_id, self.show, self.seat_ids, self.amount = user_id, show, seat_ids, amount
        self.status = BookingStatus.PENDING
        self.created_at, self.hold_expires_at = created_at, hold_expires_at
        self.payment_ref: Optional[str] = None
        self.payment: Optional[PaymentMethod] = None
        self.refunded = 0


# ===================== 3. User-facing service (the "interface") =====================
class BookingService:
    MAX_SEATS = 6
    HOLD_TTL = timedelta(minutes=5)

    def __init__(self, catalog: Catalog, refund_policy: Optional[RefundPolicy] = None,
                 clock: Callable[[], datetime] = datetime.now):
        self.catalog = catalog
        self._refund = refund_policy or TieredRefundPolicy()
        self._clock = clock
        self._bookings: Dict[str, Booking] = {}

    # ---- discover ----
    def search_movies(self, city: str, query: str = "", genre: Optional[str] = None,
                      language: Optional[str] = None) -> List[Movie]:
        return self.catalog.search_movies(city, self._clock(), query, genre, language)

    def shows(self, city: str, movie_id: str, on_date: Optional[date] = None) -> List[Show]:
        return self.catalog.shows_for(city, movie_id, self._clock(), on_date)

    # ---- choose seats ----
    def seat_map(self, show_id: str) -> str:
        show = self._show(show_id)
        st = show.statuses(self._clock())
        symbol = {SeatStatus.AVAILABLE: "o", SeatStatus.HELD: "h", SeatStatus.BOOKED: "x"}
        lines = [f"{show.movie.title} | {show.theatre.name} {show.screen.name} | "
                 f"{show.start_time:%a %d %b %H:%M}", "        ~~~~~~~ SCREEN ~~~~~~~"]
        for row, seats in show.screen.rows:
            cells = " ".join(symbol[st[s.seat_id]] for s in seats)
            lines.append(f"  {row}  {cells}   {seats[0].type.name} {show.prices[seats[0].type]}")
        lines.append("  o free   h held   x booked")
        return "\n".join(lines)

    def suggest_seats(self, show_id: str, count: int, seat_type: Optional[SeatType] = None) -> List[str]:
        """Best contiguous block in one row: closest to the row's centre, preferring middle rows."""
        show = self._show(show_id)
        st = show.statuses(self._clock())
        rows = show.screen.rows
        best, best_score = [], float("inf")
        for r_idx, (_, seats) in enumerate(rows):
            if seat_type and seats[0].type != seat_type:
                continue
            for start in range(len(seats) - count + 1):
                block = seats[start:start + count]
                if all(st[s.seat_id] == SeatStatus.AVAILABLE for s in block):
                    centre_gap = abs((start + (count - 1) / 2) - (len(seats) - 1) / 2)
                    score = centre_gap + 0.5 * abs(r_idx - (len(rows) - 1) / 2)
                    if score < best_score:
                        best, best_score = [s.seat_id for s in block], score
        if not best:
            raise SeatUnavailableError(f"No {count} adjacent seats available")
        return best

    # ---- book ----
    def hold_seats(self, user_id: str, show_id: str, seat_ids: List[str]) -> Booking:
        if not 1 <= len(seat_ids) <= self.MAX_SEATS or len(set(seat_ids)) != len(seat_ids):
            raise BookingError(f"Choose between 1 and {self.MAX_SEATS} distinct seats")
        show, now = self._show(show_id), self._clock()
        if show.start_time <= now:
            raise BookingError("Show has already started")
        expires = show.hold(seat_ids, user_id, now, self.HOLD_TTL)
        booking = Booking(user_id, show, list(seat_ids), show.price_of(seat_ids), now, expires)
        self._bookings[booking.booking_id] = booking
        return booking

    def pay(self, booking_id: str, payment: PaymentMethod) -> Booking:
        b, now = self._booking(booking_id), self._clock()
        if b.status != BookingStatus.PENDING:
            raise BookingError(f"Booking is {b.status.name}")
        try:
            self._ensure_hold(b, now)                                     # hold still valid?
        except HoldExpiredError:
            b.status = BookingStatus.EXPIRED
            raise
        result = payment.charge(b.amount, b.booking_id)
        if not result.success:
            raise BookingError(f"Payment failed: {result.error} (seats stay held until "
                               f"{b.hold_expires_at:%H:%M:%S})")
        b.show.confirm(b.seat_ids, b.user_id, now)
        b.status, b.payment_ref, b.payment = BookingStatus.CONFIRMED, result.reference, payment
        return b

    def abandon(self, booking_id: str) -> None:
        b = self._booking(booking_id)
        if b.status == BookingStatus.PENDING:
            b.show.release(b.seat_ids, b.user_id)
            b.status = BookingStatus.CANCELLED

    # ---- cancel ----
    def cancel(self, booking_id: str) -> int:
        """Returns the refunded amount."""
        b, now = self._booking(booking_id), self._clock()
        if b.status != BookingStatus.CONFIRMED:
            raise BookingError(f"Only confirmed bookings can be cancelled (status: {b.status.name})")
        pct = self._refund.refund_percent(b.show.start_time - now)
        if pct is None:
            raise BookingError("Too close to showtime to cancel")
        refund = b.amount * pct // 100
        b.payment.refund(b.payment_ref, refund)
        b.show.free_booked(b.seat_ids)                                    # seats go back on sale
        b.status, b.refunded = BookingStatus.CANCELLED, refund
        return refund

    # ---- internals ----
    def _ensure_hold(self, b: Booking, now: datetime) -> None:
        st = b.show.statuses(now)                                         # also expires stale holds
        if any(st[s] != SeatStatus.HELD for s in b.seat_ids) or b.hold_expires_at <= now:
            raise HoldExpiredError("Seat hold expired; please select seats again")

    def _show(self, show_id: str) -> Show:
        if show_id not in self.catalog.shows:
            raise BookingError(f"Unknown show: {show_id}")
        return self.catalog.shows[show_id]

    def _booking(self, booking_id: str) -> Booking:
        if booking_id not in self._bookings:
            raise BookingError(f"Unknown booking: {booking_id}")
        return self._bookings[booking_id]


# ===================== Demo =====================
if __name__ == "__main__":
    now = [datetime(2026, 12, 11, 10, 0)]
    clock = lambda: now[0]

    cat = Catalog()
    inter = Movie("M1", "Interstellar", "English", "Sci-Fi", 169)
    incep = Movie("M2", "Inception", "English", "Sci-Fi", 148)
    cat.add_movie(inter); cat.add_movie(incep)

    pvr = Theatre("T1", "PVR Forum", "Hyderabad")
    scr = Screen("S1", "Screen 1", [("A", 8, SeatType.REGULAR), ("B", 8, SeatType.REGULAR),
                                    ("C", 8, SeatType.PREMIUM), ("D", 4, SeatType.RECLINER)])
    pvr.add_screen(scr); cat.add_theatre(pvr)
    prices = {SeatType.REGULAR: 200, SeatType.PREMIUM: 350, SeatType.RECLINER: 600}

    far = Show("SH1", inter, pvr, scr, datetime(2026, 12, 14, 18, 0), prices)     # 3 days away
    soon = Show("SH2", incep, pvr, scr, datetime(2026, 12, 11, 12, 0), prices)     # in 2 hours
    for s in (far, soon): cat.add_show(s)

    svc = BookingService(cat, clock=clock)

    print("--- Search & browse ---")
    print("movies in Hyderabad matching 'inter':", [m.title for m in svc.search_movies("Hyderabad", "inter")])
    print("sci-fi movies:", [m.title for m in svc.search_movies("hyderabad", genre="sci-fi")])
    for s in svc.shows("Hyderabad", "M1"):
        print(f"  {s.show_id}: {s.theatre.name} {s.screen.name} {s.start_time:%a %d %b %H:%M}")
    try:
        cat.add_show(Show("SHX", incep, pvr, scr, datetime(2026, 12, 14, 19, 0), prices))
    except BookingError as e:
        print("Expected:", e)

    print("\n--- Seat map and suggestion ---")
    mine = svc.suggest_seats("SH1", 3)
    print("suggested for 3:", mine)
    ana = svc.hold_seats("ana", "SH1", mine)
    print(svc.seat_map("SH1"))

    print("\n--- Contention: Raj wants Ana's seats ---")
    try: svc.hold_seats("raj", "SH1", [mine[0], "D1"])
    except SeatUnavailableError as e: print("Expected:", e)
    print("D1 still free (no partial hold):", svc.seat_map("SH1").splitlines()[-2].split()[1:6])
    raj = svc.hold_seats("raj", "SH1", ["D1", "D2"])

    print("\n--- Pay ---")
    try: svc.pay(ana.booking_id, CardPayment(limit=100))
    except BookingError as e: print("Expected:", e)
    svc.pay(ana.booking_id, CardPayment(limit=5000))
    print("Ana:", ana.status.name, "| amount:", ana.amount)

    print("\n--- Raj's hold times out ---")
    now[0] += timedelta(minutes=6)
    try: svc.pay(raj.booking_id, CardPayment(5000))
    except HoldExpiredError as e: print("Expected:", e, "->", raj.status.name)
    print("recliners free again:", svc.suggest_seats("SH1", 2, SeatType.RECLINER))

    print("\n--- Cancellation ---")
    print("Ana cancels 3 days before:", svc.cancel(ana.booking_id), "refunded (100%)")
    late = svc.hold_seats("ana", "SH2", ["B4", "B5"]); svc.pay(late.booking_id, CardPayment(5000))
    now[0] += timedelta(minutes=30)                      # 1h30m before the 12:00 show
    try: svc.cancel(late.booking_id)
    except BookingError as e: print("Expected:", e)

    print("\n--- Race: 20 threads, same seat ---")
    wins, lock = [], threading.Lock()
    def grab(i):
        try:
            svc.hold_seats(f"u{i}", "SH1", ["A1"])
            with lock: wins.append(i)
        except SeatUnavailableError:
            pass
    ts = [threading.Thread(target=grab, args=(i,)) for i in range(20)]
    [t.start() for t in ts]; [t.join() for t in ts]
    print("threads that got A1:", len(wins))
