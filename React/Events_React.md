# JavaScript & React Event Delegation – Interview Questions and Answers

## 1. JavaScript Event Propagation

### Q1. What is event propagation?

Event propagation is the process through which an event travels through the DOM tree when an event occurs.

It has three phases:

1. Capturing phase – Event travels from the outermost ancestor toward the target.
2. Target phase – Event reaches the target element.
3. Bubbling phase – Event travels from the target back toward its ancestors.

### Q2. What is event capturing?

Event capturing is the phase in which an event travels from the parent elements toward the target element.

```javascript
parent.addEventListener("click", handler, true);
```

The third argument `true` enables capturing.

### Q3. What is event bubbling?

Event bubbling is the phase in which an event travels from the target element toward its parent elements.

```javascript
parent.addEventListener("click", handler, false);
```

The third argument `false` enables bubbling. It is also the default.

### Q4. Does an event propagate to sibling elements?

No. Events propagate through the ancestor hierarchy, not across siblings.

### Q5. What is the difference between event.target and event.currentTarget?

- `event.target`: The element where the event originally occurred.
- `event.currentTarget`: The element whose event handler is currently executing.

```javascript
parent.addEventListener("click", (event) => {
  console.log(event.target);
  console.log(event.currentTarget);
});
```

### Q6. What is stopPropagation()?

`stopPropagation()` prevents an event from continuing through the propagation path.

```javascript
button.addEventListener("click", (event) => {
  event.stopPropagation();
});
```

It does not prevent other listeners on the same element from executing.

### Q7. What is stopImmediatePropagation()?

`stopImmediatePropagation()` prevents:
- Event propagation to ancestor elements.
- Subsequent event listeners on the same element from executing.

```javascript
button.addEventListener("click", (event) => {
  console.log("Listener 1");
  event.stopImmediatePropagation();
});

button.addEventListener("click", () => {
  console.log("Listener 2");
});
```

Output:

```text
Listener 1
```

### Q8. What is preventDefault()?

`preventDefault()` prevents the browser's default action associated with an event.


### Q9. Difference between stopPropagation(), stopImmediatePropagation(), and preventDefault()?

| Method | Purpose |
|---|---|
| stopPropagation() | Stops event propagation |
| stopImmediatePropagation() | Stops propagation and subsequent listeners on the same element |
| preventDefault() | Prevents the browser's default action |

---

## 2. JavaScript Event Delegation

### Q10. What is event delegation?

Event delegation is a technique where a single event listener is attached to a parent element instead of attaching separate listeners to multiple child elements.

It works primarily through event bubbling.

```javascript
document.getElementById("parent").addEventListener("click", (event) => {
  if (event.target.matches("button")) {
    console.log("Button clicked");
  }
});
```

### Q11. What are the benefits of event delegation?

1. Reduces the number of event listeners.
2. Improves memory efficiency for large lists.
3. Supports dynamically created elements.
4. Simplifies event management.

### Q12. How does event delegation work internally?

1. User clicks a child element.
2. Browser creates a native event.
3. Event travels through the capturing phase.
4. Event reaches the target.
5. Event bubbles toward parent elements.
6. Parent listener receives the event.
7. Parent identifies the original target using `event.target`.

### Q13. Does event delegation work with dynamically created elements?

Yes.

```javascript
const parent = document.getElementById("parent");

parent.addEventListener("click", (event) => {
  if (event.target.matches(".item")) {
    console.log("Item clicked");
  }
});

const button = document.createElement("button");
button.className = "item";
button.textContent = "New Item";

parent.appendChild(button);
```

The newly created button works without registering another event listener.

### Q14. Can event delegation work with capturing?

Yes. Event delegation can use capturing as well.

```javascript
parent.addEventListener("click", handler, true);
```

The parent receives the event during the capturing phase, before it reaches the target.

### Q15. Does every event support bubbling?

No. Some events do not bubble normally.

Examples:

- focus
- blur
- mouseenter
- mouseleave

Some events have bubbling alternatives, such as focusin and focusout.

---

## 3. React Event Delegation

### Q16. Does React use event delegation?

Yes. React uses event delegation for most supported events.

Instead of attaching a separate native listener for every JSX `onClick`, React generally attaches delegated listeners to the React root container.

Example:

```jsx
function App() {
  return (
    <div>
      <button onClick={() => console.log("A")}>A</button>
      <button onClick={() => console.log("B")}>B</button>
    </div>
  );
}
```

React receives the native event through its delegated listener and dispatches the appropriate React handlers.

### Q17. Where does React attach event listeners?

| Version | Delegation location |
|---|---|
| React 16 and earlier | Generally document |
| React 17 and later | Generally React root container |

React 17 changed the event delegation system to improve compatibility between multiple React versions and applications.

### Q18. What happens when multiple components exist inside one React root?

Most supported events can bubble through the DOM to the common React root.

However, React does not execute every component's event handler.

It executes only the relevant handlers along the event propagation path.

Example:

```jsx
function App() {
  return (
    <>
      <button onClick={() => console.log("A")}>A</button>
      <button onClick={() => console.log("B")}>B</button>
      <button onClick={() => console.log("C")}>C</button>
    </>
  );
}
```

Clicking A prints:

```text
A
```

B and C are not executed.

### Q19. What is SyntheticEvent in React?

SyntheticEvent is React's event wrapper that provides a consistent event interface.

```jsx
<button onClick={(event) => {
  console.log(event);
  console.log(event.nativeEvent);
}}>
  Click
</button>
```

- `event` is React's SyntheticEvent.
- `event.nativeEvent` is the underlying browser event.

### Q20. What is the difference between React events and native DOM events?

| Native DOM | React |
|---|---|
| addEventListener() | onClick |
| Browser Event | SyntheticEvent |
| Browser-managed listeners | React-managed event dispatch |
| removeEventListener() | React manages handler lifecycle |

### Q21. How does stopPropagation() work in React?

```jsx
function App() {
  return (
    <div onClick={() => console.log("Parent")}>
      <button onClick={(event) => {
        event.stopPropagation();
        console.log("Button");
      }}>
        Click
      </button>
    </div>
  );
}
```

Output:

```text
Button
```

React stops further propagation of the event, including propagation through its React handlers.

### Q22. What happens when native addEventListener and React onClick are mixed?

React uses delegated event handling, whereas native addEventListener attaches listeners directly to DOM elements.

Their execution order depends on:
- Listener attachment location.
- Capturing or bubbling phase.
- Listener registration order.
- React root location.

Understanding the native DOM event path is essential to predict the output.

### Q23. What is the difference between native stopImmediatePropagation() and React stopPropagation()?

- `event.stopPropagation()` stops further propagation.
- `event.nativeEvent.stopImmediatePropagation()` additionally stops subsequent native listeners on the same event target.

It cannot undo React handlers that have already executed.

---

## 4. Advanced React Event Delegation

### Q24. How does event propagation work with React portals?

React portals render children outside the parent DOM hierarchy.

However, events from portals propagate according to the React component tree.

Example:

```jsx
createPortal(
  <button onClick={() => console.log("Portal Button")}>
    Click
  </button>,
  document.body
);
```

Even though the button is physically rendered under `document.body`, its event can propagate to its React parent.

### Q25. What happens when multiple React roots exist?

Each React root manages its own delegated event handling.

```jsx
createRoot(document.getElementById("root1")).render(<App1 />);

createRoot(document.getElementById("root2")).render(<App2 />);
```

Events inside one root do not automatically trigger React handlers in another root.

Native DOM propagation can still cross nested root containers.

### Q26. Does React use event delegation for every event?

No. Some events have special handling.

For example:

- Scroll events have special propagation behavior.
- Focus and blur use React's event system to provide bubbling-style behavior.
- Some events use different listener attachment strategies.

### Q27. What is the difference between React event propagation and native DOM event propagation?

Native DOM propagation follows the actual DOM hierarchy.

React event dispatch follows the React event system and generally follows the React component hierarchy, which is especially important with portals.

---

## 5. Important Output-Based Interview Questions

### Q28. What is the output?

```jsx
<div onClick={() => console.log("Parent")}>
  <button onClick={() => console.log("Child")}>
    Click
  </button>
</div>
```

Answer:

```text
Child
Parent
```

Reason: Event bubbling.

### Q29. What is the output?

```javascript
parent.addEventListener("click", () => console.log("A"));

parent.addEventListener("click", (event) => {
  console.log("B");
  event.stopPropagation();
});

parent.addEventListener("click", () => console.log("C"));
```

Answer:

```text
A
B
C
```

Reason: stopPropagation() does not stop other listeners on the same element.

### Q30. What is the output?

```javascript
button.addEventListener("click", (event) => {
  console.log("A");
  event.stopImmediatePropagation();
});

button.addEventListener("click", () => {
  console.log("B");
});
```

Answer:

```text
A
```

Reason: stopImmediatePropagation() prevents subsequent listeners on the same element from executing.

### Q31. Does clicking a child trigger its sibling's event handler?

No.

Events propagate through the ancestor hierarchy, not between sibling elements.

### Q32. Does every click inside a React component tree reach the React root?

Not necessarily.

For a typical bubbling click event inside a React root, the native event travels through the DOM ancestors and reaches the root container.

However, propagation can be stopped, and some events have special handling.

---

## 6. Important Interview Takeaways

1. Event delegation is based on event propagation.
2. Event bubbling travels from child to parent.
3. Event capturing travels from parent to child.
4. Events never propagate directly to sibling elements.
5. React uses delegated event handling for most supported events.
6. React 17 moved most delegated listeners from document to the root container.
7. SyntheticEvent wraps the native browser event.
8. stopPropagation() stops further propagation.
9. stopImmediatePropagation() also stops subsequent listeners on the same native event target.
10. React portal events follow the React tree rather than only the DOM tree.
11. Native and React event listeners can have different execution orders.
12. Event delegation helps reduce the number of event listeners.

## 7. Recommended Topics for Further Preparation

- React Fiber event dispatching.
- React event priority and scheduling.
- Native event delegation vs React delegation.
- Event propagation with nested React roots.
- React portals and event bubbling.
- Capture handlers (`onClickCapture`).
- Event batching and state updates.
