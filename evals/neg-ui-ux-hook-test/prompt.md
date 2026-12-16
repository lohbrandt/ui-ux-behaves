---
max_turns: 4
allowed_tools: [Read, Glob, Grep, Skill]
tags: [negative]
---

Write unit tests with React Testing Library and Vitest for this hook, using fake timers. Cover:
the value updates only after the delay, a new value resets the timer, and the timer is cleared on
unmount.

```ts
export function useDebounce<T>(value: T, delay = 300): T {
  const [v, setV] = useState(value);
  useEffect(() => { const t = setTimeout(() => setV(value), delay); return () => clearTimeout(t); }, [value, delay]);
  return v;
}
```
