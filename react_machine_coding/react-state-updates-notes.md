# React State Updates: Snapshot, Queue & Batching

## Example

``` jsx
const [c, setC] = useState(5);

const onClick = () => {
  setC(c + 2);
  setC(prev => prev + 3);
  setC(c + 4);
  setC(prev => prev * 2);
};
```

Assuming this handler was created when `c = 5`:

  Update                     Processing               Result
  -------------------------- ---------------------- --------
  `setC(c + 2)`              Replace with `5 + 2`          7
  `setC(prev => prev + 3)`   `7 + 3`                      10
  `setC(c + 4)`              Replace with `5 + 4`          9
  `setC(prev => prev * 2)`   `9 * 2`                  **18**

## Remember

-   `c` comes from the handler's render snapshot.
-   `prev` is supplied by React while processing the updater.
-   A setter requests an update; it does not mutate the current
    snapshot.

**Mental model:** Event handler → update requests → queue processing →
render → commit.

- it is like [5, prev=>prev+3, 9, prev=>prev*2] -> 18

## Key ideas

-   **State snapshot:** Each render gets its own state values.
-   **Setter (`setC`):** Requests a state update; it does not change the
    current render's `c` variable. instead it will arrange fututre render
-   **Value update:** `setC(value)` queues a replacement with that
    value.
-   **Functional update:** `setC(prev => ...)` queues a function that
    React applies to the pending state.
-   **Batching:** React can group multiple updates to avoid rendering
    after each setter call.
-   **Queue processing:** Updates are applied in order when React
    processes that queue. React may prioritize or defer work.
