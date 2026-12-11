# https://chatgpt.com/c/6b1bc40b-98d4-83e8-be4f-c5ca4698fb66

"""Lab instrument / sample / test-run management (LLD) - Python 3.9+"""
from __future__ import annotations

import threading
import uuid
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Callable, Deque, Dict, FrozenSet, Generic, Iterable, List, Optional, TypeVar


# ===================== Enums =====================
class InstrumentStatus(Enum):
    AVAILABLE = "AVAILABLE"
    BUSY = "BUSY"
    MAINTENANCE = "MAINTENANCE"


class SampleStatus(Enum):
    RECEIVED = "RECEIVED"
    IN_TEST = "IN_TEST"
    DONE = "DONE"


class RunStatus(Enum):
    CREATED = "CREATED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

    def can_move_to(self, nxt: "RunStatus") -> bool:
        # Transition rules live in one place; terminal states map to empty set
        allowed = {
            RunStatus.CREATED: {RunStatus.RUNNING, RunStatus.CANCELLED},
            RunStatus.RUNNING: {RunStatus.COMPLETED, RunStatus.FAILED},
        }
        return nxt in allowed.get(self, set())


# ===================== Domain =====================
class Instrument:
    def __init__(self, instrument_id: str, name: str, supported_tests: Iterable[str]):
        self.instrument_id = instrument_id
        self.name = name
        self._supported: FrozenSet[str] = frozenset(supported_tests)
        self._status = InstrumentStatus.AVAILABLE
        self._lock = threading.Lock()

    @property
    def status(self) -> InstrumentStatus:
        with self._lock:
            return self._status

    def supports(self, test_type: str) -> bool:
        return test_type in self._supported

    def is_available(self) -> bool:
        return self.status == InstrumentStatus.AVAILABLE

    def mark_busy(self) -> None:
        """Atomic check-and-set: no double booking."""
        with self._lock:
            if self._status != InstrumentStatus.AVAILABLE:
                raise RuntimeError(f"Instrument {self.instrument_id} not available: {self._status.name}")
            self._status = InstrumentStatus.BUSY

    def release(self) -> None:
        """Only from BUSY, so it never overwrites MAINTENANCE."""
        with self._lock:
            if self._status != InstrumentStatus.BUSY:
                raise RuntimeError(f"Instrument {self.instrument_id} not busy: {self._status.name}")
            self._status = InstrumentStatus.AVAILABLE

    def send_to_maintenance(self) -> None:
        with self._lock:
            if self._status != InstrumentStatus.AVAILABLE:
                raise RuntimeError(f"Only an available instrument can enter maintenance: {self._status.name}")
            self._status = InstrumentStatus.MAINTENANCE

    def finish_maintenance(self) -> None:
        with self._lock:
            if self._status != InstrumentStatus.MAINTENANCE:
                raise RuntimeError(f"Instrument not in maintenance: {self._status.name}")
            self._status = InstrumentStatus.AVAILABLE


@dataclass(frozen=True)
class CustodyEntry:
    status: SampleStatus
    handled_by: str
    at: datetime


class Sample:
    def __init__(self, sample_id: str, name: str):
        self.sample_id = sample_id
        self.name = name
        self._status = SampleStatus.RECEIVED
        self._custody: List[CustodyEntry] = [CustodyEntry(self._status, "SYSTEM", datetime.now())]
        self._lock = threading.Lock()

    @property
    def status(self) -> SampleStatus:
        with self._lock:
            return self._status

    def move_to(self, status: SampleStatus, handled_by: str) -> None:
        with self._lock:
            self._status = status
            self._custody.append(CustodyEntry(status, handled_by, datetime.now()))

    @property
    def custody(self) -> List[CustodyEntry]:
        with self._lock:
            return list(self._custody)


@dataclass(frozen=True)
class Scientist:
    scientist_id: str
    name: str


@dataclass(frozen=True)
class TestResult:
    """Immutable: corrections are new versions, never edits."""
    data: str
    generated_at: datetime = field(default_factory=datetime.now)


# ===================== Observer + Audit =====================
class RunListener(ABC):
    @abstractmethod
    def on_state_change(self, run: "TestRun", old: RunStatus, new: RunStatus) -> None: ...


@dataclass(frozen=True)
class AuditEntry:
    run_id: str
    old: RunStatus
    new: RunStatus
    actor: str
    at: datetime


class AuditLog(RunListener):
    def __init__(self) -> None:
        self._entries: List[AuditEntry] = []
        self._lock = threading.Lock()

    def on_state_change(self, run: "TestRun", old: RunStatus, new: RunStatus) -> None:
        with self._lock:
            self._entries.append(AuditEntry(run.run_id, old, new, run.scientist.name, datetime.now()))

    def entries_for(self, run_id: str) -> List[AuditEntry]:
        with self._lock:
            return [e for e in self._entries if e.run_id == run_id]


# ===================== TestRun =====================
class TestRun:
    __test__ = False  # stop pytest from collecting this as a test class

    def __init__(self, run_id: str, test_type: str, sample: Sample, scientist: Scientist,
                 listeners: Iterable[RunListener] = ()):
        self.run_id = run_id
        self.test_type = test_type
        self.sample = sample
        self.scientist = scientist
        self._listeners = list(listeners)

        self.instrument: Optional[Instrument] = None
        self.status = RunStatus.CREATED
        self.result: Optional[TestResult] = None
        self.failure_reason: Optional[str] = None
        self.started_at: Optional[datetime] = None
        self.completed_at: Optional[datetime] = None
        self._lock = threading.RLock()

    def start(self, instrument: Instrument) -> None:
        with self._lock:
            self._require(RunStatus.RUNNING)
            instrument.mark_busy()  # if this raises, run stays CREATED
            self.instrument = instrument
            self.started_at = datetime.now()
            self.sample.move_to(SampleStatus.IN_TEST, self.scientist.name)
            self._transition(RunStatus.RUNNING)

    def complete(self, data: str) -> None:
        with self._lock:
            self._require(RunStatus.COMPLETED)
            try:
                self.result = TestResult(data)
                self.completed_at = datetime.now()
                self.sample.move_to(SampleStatus.DONE, self.scientist.name)
                self._transition(RunStatus.COMPLETED)
            finally:
                self.instrument.release()  # always free the instrument

    def fail(self, reason: str) -> None:
        with self._lock:
            self._require(RunStatus.FAILED)
            try:
                self.failure_reason = reason
                self.completed_at = datetime.now()
                self.sample.move_to(SampleStatus.RECEIVED, self.scientist.name)  # available for retest
                self._transition(RunStatus.FAILED)
            finally:
                self.instrument.release()

    def cancel(self) -> None:
        with self._lock:
            self._require(RunStatus.CANCELLED)
            self.completed_at = datetime.now()
            self._transition(RunStatus.CANCELLED)

    def _require(self, nxt: RunStatus) -> None:
        if not self.status.can_move_to(nxt):
            raise RuntimeError(f"Run {self.run_id}: illegal transition {self.status.name} -> {nxt.name}")

    def _transition(self, nxt: RunStatus) -> None:
        old, self.status = self.status, nxt
        for listener in self._listeners:
            listener.on_state_change(self, old, nxt)


# ===================== Strategy =====================
class InstrumentSelectionStrategy(ABC):
    @abstractmethod
    def select(self, instruments: Iterable[Instrument], test_type: str) -> Optional[Instrument]: ...


class FirstAvailableStrategy(InstrumentSelectionStrategy):
    def select(self, instruments: Iterable[Instrument], test_type: str) -> Optional[Instrument]:
        return next((i for i in instruments if i.supports(test_type) and i.is_available()), None)


# ===================== Repositories =====================
T = TypeVar("T")


class InMemoryRepository(Generic[T]):
    def __init__(self, id_fn: Callable[[T], str]):
        self._id_fn = id_fn
        self._store: Dict[str, T] = {}
        self._lock = threading.Lock()

    def save(self, item: T) -> None:
        with self._lock:
            self._store[self._id_fn(item)] = item

    def find_by_id(self, item_id: str) -> Optional[T]:
        with self._lock:
            return self._store.get(item_id)

    def find_all(self) -> List[T]:
        with self._lock:
            return list(self._store.values())


# ===================== Orchestration =====================
class LabService:
    def __init__(self, instruments: InMemoryRepository[Instrument], runs: InMemoryRepository[TestRun],
                 strategy: InstrumentSelectionStrategy, *listeners: RunListener):
        self._instruments = instruments
        self._runs = runs
        self._strategy = strategy
        self._listeners = list(listeners)
        self._pending: Deque[TestRun] = deque()
        self._lock = threading.RLock()  # coarse lock; instrument-level lock is the real guarantee

    def submit(self, sample: Sample, scientist: Scientist, test_type: str) -> TestRun:
        """Create a run; start now or queue if no capable instrument is free."""
        with self._lock:
            if not any(i.supports(test_type) for i in self._instruments.find_all()):
                raise ValueError(f"No instrument supports test: {test_type}")
            run = TestRun(str(uuid.uuid4()), test_type, sample, scientist, self._listeners)
            self._runs.save(run)
            self._pending.append(run)
            self._dispatch()
            return run

    def complete(self, run_id: str, data: str) -> None:
        with self._lock:
            self._get(run_id).complete(data)
            self._dispatch()

    def fail(self, run_id: str, reason: str) -> None:
        with self._lock:
            self._get(run_id).fail(reason)
            self._dispatch()

    def cancel(self, run_id: str) -> None:
        with self._lock:
            run = self._get(run_id)
            run.cancel()
            if run in self._pending:
                self._pending.remove(run)

    def send_to_maintenance(self, instrument_id: str) -> None:
        with self._lock:
            self._instrument(instrument_id).send_to_maintenance()

    def finish_maintenance(self, instrument_id: str) -> None:
        with self._lock:
            self._instrument(instrument_id).finish_maintenance()
            self._dispatch()

    def history(self, sample_id: str) -> List[TestRun]:
        runs = [r for r in self._runs.find_all() if r.sample.sample_id == sample_id]
        return sorted(runs, key=lambda r: r.started_at or datetime.max)

    @property
    def queue_size(self) -> int:
        with self._lock:
            return len(self._pending)

    def _dispatch(self) -> None:
        """Start every queued run that has a free, capable instrument (FIFO, skips blocked ones)."""
        for run in list(self._pending):
            inst = self._strategy.select(self._instruments.find_all(), run.test_type)
            if inst is None:
                continue
            try:
                run.start(inst)
                self._pending.remove(run)
            except RuntimeError:
                pass  # lost a race for this instrument; stays queued

    def _get(self, run_id: str) -> TestRun:
        run = self._runs.find_by_id(run_id)
        if run is None:
            raise KeyError(f"Run {run_id}")
        return run

    def _instrument(self, instrument_id: str) -> Instrument:
        inst = self._instruments.find_by_id(instrument_id)
        if inst is None:
            raise KeyError(f"Instrument {instrument_id}")
        return inst


# ===================== Demo =====================
if __name__ == "__main__":
    instruments: InMemoryRepository[Instrument] = InMemoryRepository(lambda i: i.instrument_id)
    runs: InMemoryRepository[TestRun] = InMemoryRepository(lambda r: r.run_id)
    instruments.save(Instrument("I1", "HPLC-1", {"HPLC"}))
    instruments.save(Instrument("I2", "MassSpec-1", {"MS"}))

    audit = AuditLog()
    lab = LabService(instruments, runs, FirstAvailableStrategy(), audit)

    ana = Scientist("S1", "Ana")
    s1, s2 = Sample("SMP1", "Blood-A"), Sample("SMP2", "Blood-B")

    r1 = lab.submit(s1, ana, "HPLC")   # starts immediately
    r2 = lab.submit(s2, ana, "HPLC")   # queued: HPLC-1 is busy
    print(f"r1={r1.status.name} r2={r2.status.name} queue={lab.queue_size}")

    lab.complete(r1.run_id, "peak=42.1")  # frees HPLC-1, r2 auto-starts
    print(f"r1={r1.status.name} r2={r2.status.name} queue={lab.queue_size}")

    lab.fail(r2.run_id, "Column pressure error")
    print(f"r2={r2.status.name} reason={r2.failure_reason} sample={s2.status.name}")

    lab.send_to_maintenance("I1")
    try:
        lab.send_to_maintenance("I1")
    except RuntimeError as e:
        print("Expected:", e)
    lab.finish_maintenance("I1")

    print("Audit for r1:", [(e.old.name, e.new.name) for e in audit.entries_for(r1.run_id)])
    print("History SMP1:", len(lab.history("SMP1")), "run(s)")