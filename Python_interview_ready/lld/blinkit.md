# LLD for Blinkit (Quick Commerce)
Design a quick-commerce system like Blinkit where customers order groceries from the nearest dark store, stock is reserved per store, and a nearby delivery partner is assigned and tracked until the order is delivered or cancelled.

## 1. Clarifying questions

**Primary capabilities**
- Is stock tracked per dark store, or is there one global inventory?
- How is the store chosen: nearest to the customer's location, within a serviceable radius?
- Do we model delivery partner assignment?

**Error handling**
- What if one item in the cart is out of stock at order time?
- What if two customers buy the last unit at the same time?
- What if no delivery partner is free?
- Can the customer cancel? Until when?

**Scope boundaries**
- Payments, notifications, search, recommendations, promos and route/ETA calculation are out of scope.

## 2. Requirements

1. Customer location maps to the nearest serviceable dark store. If none, return an error.
2. Customer adds products to a cart, and each add is checked against that store's inventory.
3. Placing an order reserves stock for all items atomically: either everything is reserved or the order fails with an error naming the out-of-stock items.
4. After the order is placed, the system assigns the nearest available delivery partner from that store. If none are free, the order waits in a queue.
5. Order status moves through `PLACED → PACKED → OUT_FOR_DELIVERY → DELIVERED`.
6. The customer can cancel until the order is `OUT_FOR_DELIVERY`. Cancelling releases the reserved stock and frees the partner.

**Out of scope:** payments, notifications, product catalog management, route optimization, user and auth management.

## 3. Entities

Core entities: `Product`, `DarkStore`, `InventoryItem`, `Cart`, `Order`, `DeliveryPartner`, and a `Blinkit` service as the entry point.

I'm treating `User` as just a `userId` and `Location` as a simple (lat, lng) value object, since the external system owns them.

```python
class OrderStatus(Enum):
    PLACED = 1
    PACKED = 2
    OUT_FOR_DELIVERY = 3
    DELIVERED = 4
    CANCELLED = 5

class PartnerStatus(Enum):
    AVAILABLE = 1
    BUSY = 2
    OFFLINE = 3
```

## 4. Class design

```python
class Product:
    - id: string
    - name: string
    - price: float

class InventoryItem:                 # one product's stock in ONE store
    - product: Product
    - available: int
    - reserved: int
    + reserve(qty) -> bool           # atomic: available >= qty
    + release(qty) -> void           # on cancel
    + commit(qty) -> void            # on delivery (reserved -= qty)

class DarkStore:
    - id: string
    - location: Location
    - radiusKm: float
    - inventory: Map<productId, InventoryItem>
    - partners: DeliveryPartner[]
    + isServiceable(location) -> bool
    + reserveItems(items) -> void | OutOfStockError
    + releaseItems(items) -> void
    + findAvailablePartner(location) -> DeliveryPartner | None

class CartItem:
    - product: Product
    - quantity: int

class Cart:
    - userId: string
    - store: DarkStore
    - items: Map<productId, CartItem>
    + addItem(product, qty) -> void | error
    + removeItem(productId) -> void
    + getItems() -> CartItem[]

class DeliveryPartner:
    - id: string
    - location: Location
    - status: PartnerStatus
    + markBusy() / markAvailable()

class Order:
    - id: string
    - userId: string
    - store: DarkStore
    - items: CartItem[]
    - status: OrderStatus
    - partner: DeliveryPartner | None
    + updateStatus(newStatus) -> void | InvalidTransitionError
    + canCancel() -> bool

class Blinkit:                       # facade / service
    - stores: DarkStore[]
    - orders: Map<orderId, Order>
    - pendingOrders: Queue<Order>    # waiting for a partner
    + getServiceableStore(location) -> DarkStore | error
    + createCart(userId, location) -> Cart
    + placeOrder(cart) -> Order | error
    + assignPartner(order) -> void
    + updateOrderStatus(orderId, status) -> void
    + cancelOrder(orderId) -> void
```

## 5. Implementation

### Core logic and edge cases

```python
class Blinkit:

    def getServiceableStore(location):
        """
        1. scan all stores
        2. keep those where isServiceable(location)
        3. return nearest
        Edge: none serviceable -> raise NotServiceableError
        """
        best = None
        for s in stores:
            if s.isServiceable(location):
                if best is None or dist(s.location, location) < dist(best.location, location):
                    best = s
        if best is None:
            raise NotServiceableError
        return best

    def placeOrder(cart):
        """
        1. validate cart is not empty
        2. reserve ALL items at the store (all-or-nothing)
        3. create order with status PLACED
        4. try to assign a delivery partner
        Edge:
          - empty cart -> error
          - any item out of stock -> rollback reservations, raise OutOfStockError
          - no partner free -> keep order in pendingOrders
        """
        if not cart.getItems():
            raise EmptyCartError

        store = cart.store
        store.reserveItems(cart.getItems())       # raises + rolls back on failure

        order = Order(cart.userId, store, cart.getItems())
        orders[order.id] = order
        assignPartner(order)
        return order

    def assignPartner(order):
        partner = order.store.findAvailablePartner(order.store.location)
        if partner is None:
            pendingOrders.enqueue(order)          # retried when a partner frees up
            return
        partner.markBusy()
        order.partner = partner


class DarkStore:

    def reserveItems(items):
        """
        All-or-nothing reservation.
        1. try reserving each item
        2. on first failure, release everything reserved so far
        """
        reserved = []
        for it in items:
            inv = inventory.get(it.product.id)
            if inv is None or not inv.reserve(it.quantity):
                for r in reserved:
                    inventory[r.product.id].release(r.quantity)
                raise OutOfStockError(it.product.id)
            reserved.append(it)

    def findAvailablePartner(location):
        best = None
        for p in partners:
            if p.status == AVAILABLE:
                if best is None or dist(p.location, location) < dist(best.location, location):
                    best = p
        return best


class InventoryItem:
    def reserve(qty):
        with self.lock:                  # prevents two buyers taking the last unit
            if self.available < qty:
                return False
            self.available -= qty
            self.reserved += qty
            return True
```

### Order lifecycle and cancel

```python
    def updateOrderStatus(orderId, newStatus):
        """
        Valid transitions:
        PLACED -> PACKED -> OUT_FOR_DELIVERY -> DELIVERED
        Anything else -> InvalidTransitionError
        On DELIVERED: commit stock, mark partner available, then
        pull the next order from pendingOrders and assign it.
        """
        order = orders[orderId]
        order.updateStatus(newStatus)

        if newStatus == DELIVERED:
            order.store.commitItems(order.items)
            order.partner.markAvailable()
            if pendingOrders:
                assignPartner(pendingOrders.dequeue())

    def cancelOrder(orderId):
        """
        1. look up order
        2. if not order.canCancel() (OUT_FOR_DELIVERY / DELIVERED) -> raise CannotCancelError
        3. release reserved stock
        4. free partner if assigned
        5. mark CANCELLED
        """
        order = orders[orderId]
        if not order.canCancel():
            raise CannotCancelError
        order.store.releaseItems(order.items)
        if order.partner:
            order.partner.markAvailable()
        order.updateStatus(CANCELLED)
```

## 6. Design notes

- **Inventory lives per dark store, not globally.** That's what makes Blinkit different from a normal e-commerce design.
- **Reserve then commit** (like your two-phase locker extension): stock is held at order time and permanently deducted only on delivery, so cancellation is safe.
- **Concurrency:** a lock per `InventoryItem` (or an atomic compare-and-decrement) stops overselling the last unit.
- **Possible pattern upgrades:** Strategy for partner assignment (nearest, least-loaded), State pattern for order transitions, Observer for status-change notifications.

## 7. Extensions

1. **"What if a payment fails after stock is reserved?"** Add a `PAYMENT_PENDING` state with a reservation TTL (say 5 minutes). If payment doesn't confirm in time, a background job releases the stock, similar to your expiring access tokens.

2. **"What if an item is missing at packing time?"** Allow a partial fulfilment flow: the store marks the item unavailable, the order is adjusted, and the customer is refunded for that line. This needs an `OrderItem.status`.

3. **"How do you support multiple partner-assignment strategies?"** Introduce a `PartnerAssignmentStrategy` interface (`NearestStrategy`, `LeastLoadedStrategy`) and inject it into `DarkStore`.

4. **"How would you handle low stock and replenishment?"** Add a threshold on `InventoryItem` and an observer that triggers a restock event when `available < threshold`.

5. **"What if a store is out of range or closed?"** Add `DarkStoreStatus` (OPEN, CLOSED, BUSY) and make `getServiceableStore` fall back to the next nearest open store, like your `OUT_OF_SERVICE` compartment handling.

I can also draw a class diagram or write this as runnable Python if you'd like.