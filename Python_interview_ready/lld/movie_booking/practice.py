from collections import defaultdict
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional
from datetime import date, datetime, timedelta
import uuid

class BookingError(Exception):
    pass

@dataclass(frozen=True)
class Movie:
    movie_id: str
    title: str
    language: str
    genre: str
    duration_min: int

class SeatType(Enum):
    REGULAR = 1
    PREMIUM = 2
    RECLINER = 3

@dataclass(frozen=True)
class Seat:
    seat_id: str              # e.g. "C4" = row C, number 4
    row: str
    number: int
    type: SeatType

class SeatStatus(Enum):
    AVAILABLE = 0
    HELD = 1
    BOOKED = 2

class BookingStatus(Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"

class ShowSeat:
    def __init__(
        self,
        show_id: str,
        seat_id: str,
        status: SeatStatus = SeatStatus.AVAILABLE,
        booking_id: Optional[str] = None,
        hold_expires_at: Optional[datetime] = None
    ):
        self.show_id = show_id
        self.seat_id = seat_id
        self.status = status
        self.booking_id = booking_id
        self.hold_expires_at = hold_expires_at

class Screen:
    def __init__(self, screen_id: str, screen_name:str, seats: List[Seat]):
        self.screen_id = screen_id
        self.screen_name = screen_name
        self.seats = seats

class Theatre:
    def __init__(self, theatre_id: str, name: str, city: str):
        self.theatre_id, self.name, self.city = theatre_id, name, city
        self.screens: List[Screen] = []
    def add_screen(self, screen: Screen) -> None:
        self.screens.append(screen)

class Show:
    def __init__(self, show_id: str, movie: Movie, screen: Screen, start_time: datetime, prices: Dict[SeatType, int]):
        self.show_id, self.movie, self.screen = show_id, movie, screen
        self.start_time = start_time
        self.prices = prices

    @property
    def end_time(self) -> datetime:
        return self.start_time + timedelta(minutes=self.movie.duration_min)

class Booking:
    def __init__(self, user_id: str, show_id: str, seat_ids: List[str], amount: int,
                 created_at: datetime, hold_expires_at: datetime):
        self.booking_id = str(uuid.uuid4())[:8]
        self.user_id, self.show_id, self.seat_ids, self.amount = user_id, show_id, seat_ids, amount
        self.status = BookingStatus.PENDING
        self.created_at, self.hold_expires_at = created_at, hold_expires_at
        self.payment_ref: Optional[str] = None

class PaymentService:
    def initiate_payment(self, booking_id: str, amount: int):
        pass

    def verify_payment(self, payment_ref: str):
        pass

    def refund_payment(self, payment_ref: str):
        pass

class Catalog:
    SCREEN_BUFFER = timedelta(minutes=20)       # cleaning time between shows

    def __init__(self):
        self.movies: Dict[str, Movie] = {}
        self.theatres: Dict[str, Theatre] = {}
        self.shows: Dict[str, Show] = {}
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
        self.shows[show.show_id] = show
        self._shows_by_screen[show.screen.screen_id].append(show)

class BookingService:
    def __init__(self, catalog: Catalog):
        self.catalog = catalog

    def book_seats(self, user_id: str, show_id:str, seat_ids: List[str]):
        if(self.catalog.shows.get(show_id, None)):
            pass

booking_service = BookingService()
booking_service.book_seats(
    user_id="U101",
    show_id="SH101",
    seat_ids=["A1", "A2"]
)