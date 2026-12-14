"""
Design a locker system like Amazon Locker where delivery drivers can deposit packages and customers can pick them up using a code.

1. primary capabilities
2. error handling
3. scope boundaries

Primary capabilities:

- Are there different sized compartments?
- How does the customer get their code? Do we need to send an SMS or email?

Error handling:

- Can one customer have multiple packages in the system at once? Are access tokens unique per package?
- How long do the codes last? What happens to a package if it's never picked up?
- What if all compartments of a given size are full when a driver tries to deposit?

Scope boundaries:

- What's in scope for this system? Are we modeling the whole delivery flow, or just the piece from when the driver arrives at the locker until the customer picks up?

"""
"""
Requirements:

1. Carrier deposits a package by specifying size (small, medium, large)
   - System assigns an available compartment of matching size.
   - Opens compartment and returns an access token, or error if no space.

2. Upon successful deposit, an access token is generated and returned.
   - One access token per package.

3. User retrieves package by entering access token.
   - System validates code and opens compartment.
   - Throws a specific error if code is invalid or expired.

4. Access tokens expire after 7 days.
   - Expired codes are rejected if used for pickup.
   - Package remains in compartment until staff removes it.

5. Staff can open all expired compartments to manually handle packages.
   - System opens all compartments with expired tokens.
   - Staff physically removes packages and returns them to sender.

Out of scope:
- How the package gets to the locker (delivery logistics).
- How the access token reaches the customer (SMS/email notification).
"""

"""
Entities:

Compartment
Locker
AccessToken

out of scope: external system handles the state of these, so we can skip
Package - it feel like we should add package, but even pacakge will be from external service, which handles the what information it contains, it the input to our system
Carrier/Driver
User
"""

from enum import Enum


class Locker:
    - compartments: Compartments[]
    - accessTokentsMapping: Map<string, AccessTokents[]>

    + depositPackage(size) -> string | error
    + pickup(string) -> void | error
    + openExpiredCompartments() -> void

class AccessToken:
    - code: string
    - expirations: time
    - compartment: Compartment

    + isExpired() -> boolean
    + getCompartment() -> Compartment
    + getCode() -> string

class Compartment:
    - size: Size # SMALL, MEDIUM, LARGE
    - occupied: bool

    + isOccupied() -> bool
    + markOccupied() -> bool
    + markFree() -> void
    + open() -> void
    + getSize() -> Size


# Implementation
# 1. Core logic
# 2. Edge cases

class Locker:
    def depositPackage(size):
        """
        Core logic
        1. find the right comparment
        2. open the compartment
        3. mark as occupied
        4. Generate Access token
        5. Store Access token
        6. Send Access token

        Consider Edge cases
        1. No Compartment available of right size -> throw error
        """

        compartment = getAvailableCompartment(size)
        if compartment == None:
            raise NoCompartmentAvailableError
        compartment.open()
        compartment.markOccupied()
        accessToken = getAccessToken(compartment)
        code = accessToken.getCode()
        accessTokentsMapping[code] = accessToken

        return code

    def getAvailableCompartment(size):
        """
        Core logic
        1. scan all available compartment
        2. get the matched comaprtment size
        Edge cases
        1. return None if compartment not available
        """
        for c in compartments:
            if c.size == size and not c.isOccupied():
                return c
        return None

    def pickup(code: string):
        """
        Core logic
        1. Look up the code to get the accesstoken
        2. Get the compartment
        3. open the compartment
        4. mark as free
        5. remove access token from the tokens

        Edgecasee:
        1. token expired  -> raise an error
        2. code is empty
        """
        if not code:
            raise InvalidCode
        accessToken = accessTokentsMapping[code]
        if accessToken.isExpired():
            raise TokenIsExpired
        compartment = accessToken.getCompartment()
        compartment.open()
        compartment.markFree()
        del accessTokentsMapping[code]

    def openExpiredCompartments():
        """
        Core Logic:
        1. scan all access token
        2. find expired tokens
        3. get all the comparements for each
        4. open all the compartments
        5. mark all the comparements as open
        6. should i remove access token from map???
        """
        for code, accessToken in accessTokentsMapping:
            if(accessToken.isExpired()):
                compartment = accessToken.getCompartment()
                compartment.open()
                compartment.markFree()
                # we have to remove access token which are 3+ month older

"""
# Extensions

1. "What if we want to allow a smaller package to use a larger compartment as a fallback when all exact-size compartments are full?"

2. "How would you handle compartments that are broken or under maintenance?"

3. "How would you ensure packages are actually deposited before generating access tokens?"
"""

# 1. "What if we want to allow a smaller package to use a larger compartment as a fallback when all exact-size compartments are full?"

def getAvailableCompartment(requestedSize):
        sizeOrder = [SMALL, MEDIUM, LARGE]
        startIdx = sizeOrder.index(requestedSize)

        for i in range(startIdx, len(sizeOrder)):
            size = sizeOrder[i]
            for c in compartments:
                if c.size == size and not c.isOccupied():
                    return c
            return None

# 2. "How would you handle compartments that are broken or under maintenance?"

class CompartmentStatus(Enum):
    AVAILABLE = 1
    OCCUPIED = 2
    OUT_OF_SERVICE = 3


class Compartment:
    - size: Size # SMALL, MEDIUM, LARGE
    - status: CompartmentStatus

    + isAvailble() -> bool
    + markOccupied() -> bool
    + markAvailble() -> void
    + markOutOfService() -> void
    + open() -> void
    + getSize() -> Size

# 3. "How would you ensure packages are actually deposited before generating access tokens?"

# two-phase commit pattern
# 1. reserve compartment & confirm depost

class Locker:
    + reserveCompartment(size) -> reservationId
    + confirmDeposit(reservationId) -> tokenCode
    + cancelReservation(reservationId) -> void

class Compartment:
    - size: Size
    - status: CompartmentStatus  // AVAILABLE, RESERVED, OCCUPIED

class CompartmentStatus(Enum):
    AVAILABLE
    RESERVED
    OCCUPIED
    OUT_OF_SERVICE

def reserveCompartment(size):
    compartment = getAvailableCompartment(size)
    if compartment == null
        throw Error("No available compartment")

    compartment.markReserved()
    compartment.open()
    reservationId = generateReservationId()
    reservationMapping[reservationId] = compartment

    return reservationId

def confirmDeposit(reservationId):
    compartment = reservationMapping[reservationId]
    if compartment == null
        throw Error("Invalid reservation")

    compartment.markOccupied()
    accessToken = generateAccessToken(compartment)
    accessTokenMapping[accessToken.getCode()] = accessToken
    reservationMapping.remove(reservationId)

    return accessToken.getCode()