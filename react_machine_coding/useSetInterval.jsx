function useInterval(callback, delay) {
  const savedCallback = useRef(callback);

  useEffect(() => {
    savedCallback.current = callback;
  }, [callback]);

  useEffect(() => {
    if (delay === null) return;

    const id = setInterval(() => {
      savedCallback.current();
    }, delay);

    return () => clearInterval(id);
  }, [delay]);
}

export default function App() {
  const [count, setCount] = useState(0);

  useInterval(() => {
    setCount(count + 1);
    console.log(count);
  }, null);

  return <div>{count}</div>;
}


/*
useEffect manages side effects.
Use it to create the interval after the component renders.

Always clear the interval.
Return a cleanup function using clearInterval() to prevent memory leaks.

Understand stale closures.
A callback can capture state values from an older render.

Use useRef to store the latest callback.
ref.current can be updated without triggering a re-render.


Separate callback updates from interval creation.
Use two effects: one to update the callback ref and another to manage the interval.


Don't put the callback in the interval effect's dependency array.
Otherwise, a new callback reference on every render can unnecessarily recreate the interval.


Use [delay] as the interval effect dependency.
When delay changes, React cleans up the old interval and creates a new one.


Support null to pause the interval.
Returning early prevents creating an interval. React still runs the previous cleanup when dependencies change.

Use functional state updates when possible.
setCount(prev => prev + 1);

This avoids relying on a potentially stale state value.

Understand the effect lifecycle.
When dependencies change, React runs the previous cleanup before executing the new effect. Cleanup also runs on unmount.
*/