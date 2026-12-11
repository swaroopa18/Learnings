"""Notification system (email / SMS / push) - Strategy + Factory - Python 3.9+"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Dict, List, Optional


# ===================== Enums / errors =====================
class Channel(Enum):
    EMAIL = "EMAIL"
    SMS = "SMS"
    PUSH = "PUSH"


class Priority(Enum):
    NORMAL = 1   # first channel that works (fallback chain)
    URGENT = 2   # every enabled channel


class ChannelUnavailable(Exception):
    """User has no address for this channel."""


# ===================== Domain =====================
@dataclass
class User:
    user_id: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    push_token: Optional[str] = None
    preferences: List[Channel] = field(default_factory=lambda: [Channel.PUSH, Channel.EMAIL, Channel.SMS])


@dataclass(frozen=True)
class Notification:
    subject: str
    body: str
    priority: Priority = Priority.NORMAL
    notification_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])


@dataclass(frozen=True)
class DeliveryResult:
    channel: Channel
    success: bool
    attempts: int
    error: Optional[str] = None


# A transport is the "provider" (SMTP, Twilio, FCM...) - injectable so channels are testable
Transport = Callable[[str, str, str], None]   # (address, subject, body)


# ===================== Strategy: one class per channel =====================
class NotificationChannel(ABC):
    channel: Channel

    def __init__(self, transport: Transport):
        self._transport = transport

    @abstractmethod
    def address_of(self, user: User) -> Optional[str]: ...

    def format(self, n: Notification) -> str:        # channel-specific shaping
        return n.body

    def send(self, user: User, n: Notification) -> None:
        address = self.address_of(user)
        if not address:
            raise ChannelUnavailable(f"{user.name} has no {self.channel.name} address")
        self._transport(address, n.subject, self.format(n))


class EmailChannel(NotificationChannel):
    channel = Channel.EMAIL

    def address_of(self, user): return user.email


class SmsChannel(NotificationChannel):
    channel = Channel.SMS
    MAX_LEN = 160

    def address_of(self, user): return user.phone

    def format(self, n):                              # SMS has no subject and a length cap
        text = f"{n.subject}: {n.body}"
        return text if len(text) <= self.MAX_LEN else text[: self.MAX_LEN - 3] + "..."


class PushChannel(NotificationChannel):
    channel = Channel.PUSH

    def address_of(self, user): return user.push_token

    def format(self, n): return n.body[:100]


# ===================== Factory (registry-based) =====================
class ChannelFactory:
    """Adding a channel = register a creator; no existing code is edited (Open/Closed)."""

    def __init__(self):
        self._creators: Dict[Channel, Callable[[], NotificationChannel]] = {}

    def register(self, channel: Channel, creator: Callable[[], NotificationChannel]) -> None:
        self._creators[channel] = creator

    def create(self, channel: Channel) -> NotificationChannel:
        if channel not in self._creators:
            raise ValueError(f"No sender registered for {channel.name}")
        return self._creators[channel]()

    @staticmethod
    def default(transports: Dict[Channel, Transport]) -> "ChannelFactory":
        f = ChannelFactory()
        f.register(Channel.EMAIL, lambda: EmailChannel(transports[Channel.EMAIL]))
        f.register(Channel.SMS, lambda: SmsChannel(transports[Channel.SMS]))
        f.register(Channel.PUSH, lambda: PushChannel(transports[Channel.PUSH]))
        return f


# ===================== Service =====================
class NotificationService:
    def __init__(self, factory: ChannelFactory, max_attempts: int = 3):
        self._factory = factory
        self._max_attempts = max_attempts
        self.log: List[DeliveryResult] = []

    def send(self, user: User, n: Notification) -> List[DeliveryResult]:
        results: List[DeliveryResult] = []
        for ch in user.preferences:
            result = self._deliver(user, n, ch)
            results.append(result)
            self.log.append(result)
            if result.success and n.priority == Priority.NORMAL:
                break                                  # fallback chain stops at first success
        return results

    def _deliver(self, user: User, n: Notification, ch: Channel) -> DeliveryResult:
        sender = self._factory.create(ch)
        last_error = None
        for attempt in range(1, self._max_attempts + 1):
            try:
                sender.send(user, n)
                return DeliveryResult(ch, True, attempt)
            except ChannelUnavailable as e:            # retrying cannot help
                return DeliveryResult(ch, False, attempt, str(e))
            except Exception as e:                     # transient provider failure -> retry
                last_error = str(e)
        return DeliveryResult(ch, False, self._max_attempts, last_error)


# ===================== Demo =====================
if __name__ == "__main__":
    outbox: List[str] = []

    def recorder(name: str) -> Transport:
        return lambda addr, subj, body: outbox.append(f"{name} -> {addr}: {body}")

    def flaky_push(fail_times: int) -> Transport:
        state = {"n": 0}
        def send(addr, subj, body):
            state["n"] += 1
            if state["n"] <= fail_times:
                raise ConnectionError("push gateway timeout")
            outbox.append(f"PUSH -> {addr}: {body}")
        return send

    factory = ChannelFactory.default({
        Channel.EMAIL: recorder("EMAIL"),
        Channel.SMS: recorder("SMS"),
        Channel.PUSH: flaky_push(fail_times=3),        # push is down for the first send
    })
    svc = NotificationService(factory)

    ana = User("U1", "Ana", email="ana@x.com", phone="+91-99999", push_token="tok123")
    bob = User("U2", "Bob", email="bob@x.com")         # no phone, no push token

    print("1) Normal to Ana (push is down -> falls back to email)")
    for r in svc.send(ana, Notification("Order shipped", "Your order #42 is on the way")):
        print("  ", r)

    print("2) Urgent to Ana (all channels)")
    for r in svc.send(ana, Notification("Security alert", "New login detected", Priority.URGENT)):
        print("  ", r)

    print("3) Normal to Bob (push/SMS unavailable -> email)")
    for r in svc.send(bob, Notification("Welcome", "Thanks for signing up")):
        print("  ", r)

    print("outbox:", *outbox, sep="\n  ")

    # Extensibility: a new channel needs only a class + one register() call
    class SlackChannel(NotificationChannel):
        channel = Channel.EMAIL                        # (would add Channel.SLACK to the enum)
        def address_of(self, user): return user.email
    factory.register(Channel.EMAIL, lambda: SlackChannel(recorder("SLACK")))
    svc.send(bob, Notification("Hi", "swapped sender"))
    print("after re-register:", outbox[-1])
