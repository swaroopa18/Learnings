/**
 * ============================================================================
 * EVENT EMITTER IMPLEMENTATION & INTERVIEW NOTES
 * ============================================================================
 *
 * KEY NOTES & IMPORTANT POINTS:
 * 1. Binding `this` in constructor:
 *    Ensures `subscribe` and `emit` keep their `this` context even if
 *    destructured (e.g., `const { subscribe, emit } = emitter`).
 *
 * 2. Guard in `emit`:
 *    Always check `if (!callbacks) return;` so emitting an event with no
 *    listeners doesn't throw a TypeError.
 *
 * 3. Safe Iteration in `emit` (`[...callbacks]`):
 *    Iterating over a shallow copy prevents a classic bug where a callback
 *    calls `release()` during `emit()`, shifting array indices and skipping
 *    the next listener.
 *
 * 4. Closures in `release()`:
 *    Every `subscribe()` call creates a closure for `release()`, capturing
 *    its own `isReleased` flag, `type`, and callback/subscription reference.
 *
 * 5. Calling `release()` multiple times:
 *    The `isReleased` boolean flag makes subsequent calls to `release()` a
 *    safe no-op.
 *
 * 6. Comparing the two `release()` approaches:
 *    - Approach 1 (`indexOf` + `splice`):
 *      * Guard with `if (index !== -1)` because `splice(-1, 1)` deletes the
 *        LAST element in JavaScript!
 *      * Mutates the array in place.
 *      * Handles duplicate subscriptions (removes only ONE instance).
 *    - Approach 2 (`{ callback }` wrapper + `filter`):
 *      * Wrapping in `{ callback }` creates a unique object reference in
 *        memory for each subscription.
 *      * `filter()` creates a new array without mutating during iteration.
 *      * Also handles duplicate subscriptions cleanly because objects are
 *        compared by reference, not value.
 */

// ============================================================================
// APPROACH 1: indexOf() + splice()
// ============================================================================
class EventEmitterSplice {
  constructor() {
    this.listeners = {};
    this.subscribe = this.subscribe.bind(this);
    this.emit = this.emit.bind(this);
  }

  subscribe(type, callback) {
    if (!this.listeners[type]) {
      this.listeners[type] = [];
    }

    this.listeners[type].push(callback);
    let isReleased = false;

    return {
      release: () => {
        if (isReleased) return;
        isReleased = true;

        const index = this.listeners[type].indexOf(callback);
        // Important: check index !== -1 because splice(-1, 1) deletes the last item
        if (index !== -1) {
          this.listeners[type].splice(index, 1);
        }
      },
    };
  }

  emit(type, ...params) {
    const callbacks = this.listeners[type];
    if (!callbacks) return;

    // Shallow copy prevents skipping listeners if release() is called during emit
    for (const callback of [...callbacks]) {
      callback(...params);
    }
  }
}

// ============================================================================
// APPROACH 2: Unique { callback } wrapper + filter()
// ============================================================================
class EventEmitterFilter {
  constructor() {
    this.listeners = {};
    this.subscribe = this.subscribe.bind(this);
    this.emit = this.emit.bind(this);
  }

  subscribe(type, callback) {
    if (!this.listeners[type]) {
      this.listeners[type] = [];
    }

    // Wrap callback in a new object so each subscription has a unique reference
    const subscription = { callback };
    this.listeners[type].push(subscription);
    let isReleased = false;

    return {
      release: () => {
        if (isReleased) return;
        isReleased = true;

        this.listeners[type] = this.listeners[type].filter(
          (sub) => sub !== subscription
        );
      },
    };
  }

  emit(type, ...params) {
    const callbacks = this.listeners[type];
    if (!callbacks) return;

    for (const sub of [...callbacks]) {
      sub.callback(...params);
    }
  }
}

// ============================================================================
// EXAMPLE USAGE & TESTS
// ============================================================================
function onUserLogin(username, role) {
  console.log(`${username} logged in as ${role}`);
}

console.log("--- Testing Approach 1: splice() ---");
const emitter1 = new EventEmitterSplice();
const sub1 = emitter1.subscribe('login', onUserLogin);
const sub2 = emitter1.subscribe('login', (username) => {
  console.log(`Welcome, ${username}!`);
});

emitter1.emit('login', 'Alex', 'admin');
// Output:
// Alex logged in as admin
// Welcome, Alex!

sub1.release();
sub1.release(); // Safe no-op

emitter1.emit('login', 'Jordan', 'guest');
// Output:
// Welcome, Jordan!

console.log("\n--- Testing Approach 2: filter() with { callback } ---");
const emitter2 = new EventEmitterFilter();
const subA = emitter2.subscribe('login', onUserLogin);
const subB = emitter2.subscribe('login', onUserLogin); // Duplicate callback

emitter2.emit('login', 'Alex', 'admin');
// Output:
// Alex logged in as admin
// Alex logged in as admin

subA.release();
subA.release(); // Safe no-op

emitter2.emit('login', 'Jordan', 'guest');
// Output (only subB remains):
// Jordan logged in as guest
