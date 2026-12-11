"""Parking lot LLD - Python 3.9+"""
from __future__ import annotations

import math
import threading
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
from typing import Callable, Dict, List, Optional


# ===================== Enums =====================
class VehicleType(Enum):
    MOTORCYCLE = 1
    CAR = 2
    TRUCK = 3


class SpotType(Enum):
    SMALL = 1
    MEDIUM = 2
    LARGE = 3


# Which spot sizes can hold which vehicle (smallest fit listed first)
FITS: Dict[VehicleType, List[SpotType]] = {
    VehicleType.MOTORCYCLE: [SpotType.SMALL, SpotType.MEDIUM, SpotType.LARGE],
    VehicleType.CAR: [SpotType.MEDIUM, SpotType.LARGE],
    VehicleType.TRUCK: [SpotType.LARGE],
}


class ParkingFullError(Exception):
    pass


# ===================== Vehicles =====================
@dataclass(frozen=True)
class Vehicle:
    plate: str
    type: VehicleType


class Motorcycle(Vehicle):
    def __init__(self, plate: str): super().__init__(plate, VehicleType.MOTORCYCLE)


class Car(Vehicle):
    def __init__(self, plate: str): super().__init__(plate, VehicleType.CAR)


class Truck(Vehicle):
    def __init__(self, plate: str): super().__init__(plate, VehicleType.TRUCK)


# ===================== Spot & Floor =====================
class ParkingSpot:
    def __init__(self, spot_id: str, spot_type: SpotType, floor_no: int):
        self.spot_id = spot_id
        self.type = spot_type
        self.floor_no = floor_no
        self._vehicle: Optional[Vehicle] = None
        self._lock = threading.Lock()

    def is_free(self) -> bool:
        with self._lock:
            return self._vehicle is None

    def can_fit(self, vehicle: Vehicle) -> bool:
        return self.type in FITS[vehicle.type]

    def try_park(self, vehicle: Vehicle) -> bool:
        """Atomic check-and-set: two threads can never take the same spot."""
        with self._lock:
            if self._vehicle is not None or not self.can_fit(vehicle):
                return False
            self._vehicle = vehicle
            return True

    def free(self) -> None:
        with self._lock:
            self._vehicle = None


class Floor:
    def __init__(self, number: int, spots: List[ParkingSpot]):
        self.number = number
        self.spots = spots

    def free_count(self) -> Dict[SpotType, int]:
        counts = {t: 0 for t in SpotType}
        for s in self.spots:
            if s.is_free():
                counts[s.type] += 1
        return counts


# ===================== Strategies =====================
class SpotAllocationStrategy(ABC):
    @abstractmethod
    def candidates(self, floors: List[Floor], vehicle: Vehicle) -> List[ParkingSpot]:
        """Return fitting free spots, best first."""


class NearestBestFitStrategy(SpotAllocationStrategy):
    """Lowest floor first, then smallest spot that fits (saves big spots for big vehicles)."""
    def candidates(self, floors, vehicle):
        fits = FITS[vehicle.type]
        found = [s for f in floors for s in f.spots if s.can_fit(vehicle) and s.is_free()]
        return sorted(found, key=lambda s: (s.floor_no, fits.index(s.type)))


class PricingStrategy(ABC):
    @abstractmethod
    def fee(self, vehicle: Vehicle, entry: datetime, exit_: datetime) -> float: ...


class HourlyPricing(PricingStrategy):
    RATES = {VehicleType.MOTORCYCLE: 10.0, VehicleType.CAR: 20.0, VehicleType.TRUCK: 40.0}

    def fee(self, vehicle, entry, exit_):
        hours = max(1, math.ceil((exit_ - entry).total_seconds() / 3600))  # min 1h, round up
        return hours * self.RATES[vehicle.type]


# ===================== Ticket =====================
class Ticket:
    def __init__(self, vehicle: Vehicle, spot: ParkingSpot, entry_time: datetime):
        self.ticket_id = str(uuid.uuid4())[:8]
        self.vehicle = vehicle
        self.spot = spot
        self.entry_time = entry_time
        self.exit_time: Optional[datetime] = None
        self.fee: Optional[float] = None

    @property
    def is_active(self) -> bool:
        return self.exit_time is None


# ===================== Parking lot (facade) =====================
class ParkingLot:
    def __init__(self, floors: List[Floor],
                 allocation: SpotAllocationStrategy = None,
                 pricing: PricingStrategy = None,
                 clock: Callable[[], datetime] = datetime.now):
        self._floors = floors
        self._allocation = allocation or NearestBestFitStrategy()
        self._pricing = pricing or HourlyPricing()
        self._clock = clock                       # injectable for tests
        self._tickets: Dict[str, Ticket] = {}
        self._parked_plates: Dict[str, str] = {}  # plate -> ticket_id
        self._lock = threading.Lock()             # guards the two maps only

    def park(self, vehicle: Vehicle) -> Ticket:
        with self._lock:
            if vehicle.plate in self._parked_plates:
                raise ValueError(f"{vehicle.plate} is already parked")

        for spot in self._allocation.candidates(self._floors, vehicle):
            if spot.try_park(vehicle):            # lost the race? try next candidate
                ticket = Ticket(vehicle, spot, self._clock())
                with self._lock:
                    self._tickets[ticket.ticket_id] = ticket
                    self._parked_plates[vehicle.plate] = ticket.ticket_id
                return ticket
        raise ParkingFullError(f"No spot available for {vehicle.type.name}")

    def unpark(self, ticket_id: str) -> Ticket:
        with self._lock:
            ticket = self._tickets.get(ticket_id)
            if ticket is None or not ticket.is_active:
                raise ValueError(f"Invalid or already used ticket: {ticket_id}")
            ticket.exit_time = self._clock()
            self._parked_plates.pop(ticket.vehicle.plate, None)
        ticket.fee = self._pricing.fee(ticket.vehicle, ticket.entry_time, ticket.exit_time)
        ticket.spot.free()
        return ticket

    def availability(self) -> Dict[int, Dict[str, int]]:
        return {f.number: {t.name: n for t, n in f.free_count().items()} for f in self._floors}


# ===================== Demo =====================
def build_lot(floors=2, small=2, medium=3, large=1, clock=datetime.now) -> ParkingLot:
    result = []
    for n in range(1, floors + 1):
        spots = []
        for t, count in ((SpotType.SMALL, small), (SpotType.MEDIUM, medium), (SpotType.LARGE, large)):
            spots += [ParkingSpot(f"F{n}-{t.name[0]}{i + 1}", t, n) for i in range(count)]
        result.append(Floor(n, spots))
    return ParkingLot(result, clock=clock)


if __name__ == "__main__":
    now = [datetime(2026, 12, 11, 9, 0)]          # fake clock
    lot = build_lot(floors=1, small=1, medium=1, large=1, clock=lambda: now[0])

    t1 = lot.park(Motorcycle("MC-1"))             # -> small
    t2 = lot.park(Car("CAR-1"))                   # -> medium
    t3 = lot.park(Motorcycle("MC-2"))             # small taken, medium taken -> large
    print("spots:", t1.spot.spot_id, t2.spot.spot_id, t3.spot.spot_id)

    try:
        lot.park(Truck("TRK-1"))
    except ParkingFullError as e:
        print("Expected:", e)

    try:
        lot.park(Car("CAR-1"))
    except ValueError as e:
        print("Expected:", e)

    now[0] += timedelta(hours=2, minutes=10)      # 2h10m -> billed 3h
    done = lot.unpark(t2.ticket_id)
    print(f"CAR-1 fee: {done.fee}")                # 3 * 20 = 60

    try:
        lot.unpark(t2.ticket_id)
    except ValueError as e:
        print("Expected:", e)

    print("availability:", lot.availability())
    t4 = lot.park(Car("CAR-2"))                   # reuses freed medium spot
    print("CAR-2 spot:", t4.spot.spot_id)
