"""Elevator system LLD - LOOK/SCAN scheduling + cost-based dispatch - Python 3.9+"""
from __future__ import annotations

import heapq
import threading
from abc import ABC, abstractmethod
from enum import Enum
from typing import Callable, Dict, List, Optional, Set, Tuple


# ===================== Enums / errors =====================
class Direction(Enum):
    UP = 1
    DOWN = -1
    IDLE = 0


class ElevatorState(Enum):
    IDLE = "IDLE"
    MOVING = "MOVING"
    DOORS_OPEN = "DOORS_OPEN"


class PeakMode(Enum):
    NORMAL = "NORMAL"
    UP_PEAK = "UP_PEAK"        # morning: everyone leaves the lobby
    DOWN_PEAK = "DOWN_PEAK"    # evening: everyone heads to the lobby


class ElevatorError(Exception):
    pass


# ===================== 1. Elevator model =====================
class Elevator:
    """One car. Pending stops live in two heaps so the next stop is O(1) and adding is O(log n):
       up_stops   (min-heap) - floors above the car, served while travelling UP
       down_stops (max-heap) - floors below the car, served while travelling DOWN
    Invariant: every up stop is above current_floor, every down stop is below it."""

    def __init__(self, elevator_id: str, start_floor: int = 0):
        self.elevator_id = elevator_id
        self.current_floor = start_floor
        self.direction = Direction.IDLE
        self.state = ElevatorState.IDLE
        self.full = False                       # set by the load sensor
        self.accepting_requests = True          # False = drain mode (maintenance)
        self._up: List[int] = []
        self._down: List[int] = []              # stored negated for max-heap behaviour
        self._up_set: Set[int] = set()
        self._down_set: Set[int] = set()
        self._arrival_listeners: List[Callable[["Elevator", int], None]] = []
        self._lock = threading.RLock()

    # ---- observer hook ----
    def on_arrival(self, listener: Callable[["Elevator", int], None]) -> None:
        self._arrival_listeners.append(listener)

    # ---- read-only helpers used by dispatch strategies ----
    def stop_count(self) -> int:
        return len(self._up_set) + len(self._down_set)

    def highest_pending(self) -> int:
        return max(self._up_set, default=self.current_floor)

    def lowest_pending(self) -> int:
        return min(self._down_set, default=self.current_floor)

    def is_idle(self) -> bool:
        return self.stop_count() == 0 and self.state != ElevatorState.DOORS_OPEN

    # ---- requests ----
    def add_stop(self, floor: int) -> None:
        with self._lock:
            if floor == self.current_floor:
                self._open_doors()              # already here
            elif floor > self.current_floor:
                if floor not in self._up_set:   # duplicate requests collapse into one stop
                    self._up_set.add(floor)
                    heapq.heappush(self._up, floor)
            else:
                if floor not in self._down_set:
                    self._down_set.add(floor)
                    heapq.heappush(self._down, -floor)

    # ---- one clock tick ----
    def step(self) -> None:
        with self._lock:
            if self.state == ElevatorState.DOORS_OPEN:       # doors take one tick to close
                self.state = ElevatorState.IDLE
                return
            self._choose_direction()
            if self.direction == Direction.IDLE:
                self.state = ElevatorState.IDLE
                return
            self.state = ElevatorState.MOVING
            self.current_floor += self.direction.value
            if self.direction == Direction.UP and self._up and self._up[0] == self.current_floor:
                heapq.heappop(self._up); self._up_set.discard(self.current_floor)
                self._open_doors()
            elif self.direction == Direction.DOWN and self._down and -self._down[0] == self.current_floor:
                heapq.heappop(self._down); self._down_set.discard(self.current_floor)
                self._open_doors()

    def _choose_direction(self) -> None:
        """LOOK: keep sweeping while stops remain ahead; reverse only when nothing is ahead."""
        if self.direction == Direction.UP and self._up:
            return
        if self.direction == Direction.DOWN and self._down:
            return
        if self._up and self._down:                          # both sides: go to the nearer first
            up_dist = self._up[0] - self.current_floor
            down_dist = self.current_floor + self._down[0]   # _down[0] is negative
            self.direction = Direction.UP if up_dist <= down_dist else Direction.DOWN
        elif self._up:
            self.direction = Direction.UP
        elif self._down:
            self.direction = Direction.DOWN
        else:
            self.direction = Direction.IDLE

    def _open_doors(self) -> None:
        self.state = ElevatorState.DOORS_OPEN
        for l in self._arrival_listeners:
            l(self, self.current_floor)


# ===================== 2. Dispatch strategies =====================
class DispatchStrategy(ABC):
    @abstractmethod
    def select(self, elevators: List[Elevator], floor: int, direction: Direction) -> Optional[Elevator]: ...


def travel_cost(e: Elevator, floor: int, direction: Direction) -> float:
    """Estimated floors the car must travel before it can serve this hall call."""
    if e.full or not e.accepting_requests:
        return float("inf")
    cur = e.current_floor
    if e.direction == Direction.IDLE:
        cost = abs(cur - floor)
    elif e.direction == Direction.UP:
        if floor > cur and direction == Direction.UP:
            cost = floor - cur                                # on the way, same direction
        else:                                                 # must finish the sweep and come back
            top = max(e.highest_pending(), floor)
            cost = (top - cur) + (top - floor)
    else:
        if floor < cur and direction == Direction.DOWN:
            cost = cur - floor
        else:
            bottom = min(e.lowest_pending(), floor)
            cost = (cur - bottom) + (floor - bottom)
    return cost + 0.5 * e.stop_count()                        # small penalty balances load


class NearestCarStrategy(DispatchStrategy):
    def select(self, elevators, floor, direction):
        best = min(elevators, key=lambda e: travel_cost(e, floor, direction))
        return best if travel_cost(best, floor, direction) != float("inf") else None


class ZonedStrategy(DispatchStrategy):
    """Peak-hour strategy: each car serves the lobby plus one band of floors (fewer stops per trip)."""
    def __init__(self, zones: Dict[str, Tuple[int, int]], lobby: int = 0):
        self.zones, self.lobby = zones, lobby

    def select(self, elevators, floor, direction):
        eligible = [e for e in elevators
                    if self.zones[e.elevator_id][0] <= floor <= self.zones[e.elevator_id][1]]
        pool = eligible or elevators                          # fall back if no zone covers the floor
        best = min(pool, key=lambda e: travel_cost(e, floor, direction))
        return best if travel_cost(best, floor, direction) != float("inf") else None


# ===================== 3. Controller (request processing + peak handling) =====================
class ElevatorController:
    def __init__(self, num_floors: int, elevators: List[Elevator],
                 strategy: Optional[DispatchStrategy] = None, lobby: int = 0):
        self.num_floors = num_floors
        self.elevators = elevators
        self.lobby = lobby
        self._strategy = strategy or NearestCarStrategy()
        self._mode = PeakMode.NORMAL
        self._pending: Dict[Tuple[int, Direction], str] = {}  # active hall calls -> assigned car
        self._lock = threading.RLock()
        for e in elevators:
            e.on_arrival(self._on_arrival)

    # ---- external (hall) button ----
    def request_hall(self, floor: int, direction: Direction) -> Elevator:
        with self._lock:
            self._validate(floor)
            if direction == Direction.UP and floor == self.num_floors - 1:
                raise ElevatorError("No UP button on the top floor")
            if direction == Direction.DOWN and floor == 0:
                raise ElevatorError("No DOWN button on the ground floor")
            key = (floor, direction)
            if key in self._pending:                           # button already lit: don't dispatch twice
                return self._by_id(self._pending[key])
            car = self._strategy.select(self.elevators, floor, direction)
            if car is None:
                raise ElevatorError("No elevator available")
            self._pending[key] = car.elevator_id
            car.add_stop(floor)
            return car

    # ---- internal (in-car) button ----
    def request_car(self, elevator_id: str, floor: int) -> None:
        with self._lock:
            self._validate(floor)
            self._by_id(elevator_id).add_stop(floor)

    # ---- clock ----
    def step(self) -> None:
        with self._lock:
            for e in self.elevators:
                e.step()
            if self._mode != PeakMode.NORMAL:
                self._park_idle_cars()

    # ---- peak handling ----
    def set_mode(self, mode: PeakMode, strategy: Optional[DispatchStrategy] = None) -> None:
        with self._lock:
            self._mode = mode
            self._strategy = strategy or NearestCarStrategy()

    def _park_idle_cars(self) -> None:
        """UP_PEAK: idle cars wait at the lobby. DOWN_PEAK: idle cars wait at the top (demand starts up there)."""
        target = self.lobby if self._mode == PeakMode.UP_PEAK else self.num_floors - 1
        for e in self.elevators:
            if e.is_idle() and e.accepting_requests and e.current_floor != target:
                e.add_stop(target)

    # ---- maintenance: drain mode ----
    def set_out_of_service(self, elevator_id: str) -> None:
        self._by_id(elevator_id).accepting_requests = False   # finishes current stops, takes no new ones

    def set_in_service(self, elevator_id: str) -> None:
        self._by_id(elevator_id).accepting_requests = True

    # ---- internals ----
    def _on_arrival(self, elevator: Elevator, floor: int) -> None:
        for key in [k for k, v in self._pending.items() if k[0] == floor and v == elevator.elevator_id]:
            del self._pending[key]                             # hall call answered

    def _validate(self, floor: int) -> None:
        if not 0 <= floor < self.num_floors:
            raise ElevatorError(f"Invalid floor: {floor}")

    def _by_id(self, elevator_id: str) -> Elevator:
        for e in self.elevators:
            if e.elevator_id == elevator_id:
                return e
        raise ElevatorError(f"Unknown elevator: {elevator_id}")


# ===================== Building (ties the model together) =====================
class Building:
    def __init__(self, num_floors: int, start_floors: Dict[str, int]):
        self.num_floors = num_floors
        self.elevators = [Elevator(i, f) for i, f in start_floors.items()]
        self.controller = ElevatorController(num_floors, self.elevators)

    def snapshot(self) -> str:
        return "  ".join(f"{e.elevator_id}@{e.current_floor}{ {Direction.UP: '^', Direction.DOWN: 'v', Direction.IDLE: '-'}[e.direction]}"
                         + ("[open]" if e.state == ElevatorState.DOORS_OPEN else "") for e in self.elevators)


# ===================== Demo =====================
def run(b: Building, ticks: int, label: str = "") -> None:
    for t in range(ticks):
        b.controller.step()
        print(f"  t{t + 1:02d}  {b.snapshot()}")


if __name__ == "__main__":
    print("== 1. Nearest-car dispatch ==")
    b = Building(10, {"A": 0, "B": 5, "C": 9})
    car = b.controller.request_hall(3, Direction.UP)
    print("hall call 3/UP ->", car.elevator_id, "(B is 2 floors away; A is 3)")
    dup = b.controller.request_hall(3, Direction.UP)
    print("duplicate press collapses onto", dup.elevator_id, "- no second car sent")

    print("\n== 2. LOOK sweep: car A at 0 gets stops 6, 2, then 4 mid-trip, then 1 behind it ==")
    b = Building(10, {"A": 0})
    for f in (6, 2): b.controller.request_car("A", f)
    run(b, 3)                                            # reaches floor 2, doors open
    b.controller.request_car("A", 4)                     # new stop on the way up: merged into the sweep
    b.controller.request_car("A", 1)                     # behind the car: waits for the down sweep
    run(b, 14)
    print("  order served: 2 -> 4 -> 6 (going up), then 1 (coming down)")

    print("\n== 3. Up-peak: idle cars return to the lobby, zoned dispatch ==")
    b = Building(10, {"A": 4, "B": 7, "C": 9})
    b.controller.set_mode(PeakMode.UP_PEAK, ZonedStrategy({"A": (0, 3), "B": (4, 6), "C": (7, 9)}))
    run(b, 11)
    print("  all idle cars parked at lobby:", [e.current_floor for e in b.elevators])
    for f in (2, 5, 8):
        print(f"  hall call {f}/UP ->", b.controller.request_hall(f, Direction.UP).elevator_id)

    print("\n== 4. Drain mode and full car ==")
    b = Building(10, {"A": 0, "B": 9})
    b.controller.set_out_of_service("A")
    print("A out of service, hall call 1/UP ->", b.controller.request_hall(1, Direction.UP).elevator_id)
    b.controller.set_in_service("A"); b.elevators[0].full = True
    print("A full, hall call 2/UP ->", b.controller.request_hall(2, Direction.UP).elevator_id)

    print("\n== 5. Validation ==")
    for f, d in ((9, Direction.UP), (0, Direction.DOWN), (12, Direction.UP)):
        try: b.controller.request_hall(f, d)
        except ElevatorError as e: print("  Expected:", e)
