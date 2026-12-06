``` jsx
useEffect(() => {
  const id = setInterval(() => setC(c + 1), 1000);
  return () => clearInterval(id);
}, []);
```

- Stale closure. The effect captured c = 0 on the first render and never re-runs. Fix with setC(p => p + 1), or add c to the deps (which resets the interval every tick, a worse design). Follow-up: "What if the callback needs the latest props.onTick?" Use the useLatest ref pattern.