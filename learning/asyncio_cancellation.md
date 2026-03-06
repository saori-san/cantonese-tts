# Deep Dive: Python asyncio Cancellation

## The Problem

When I fetch 50 HN stories concurrently and one fails, what happens to the other 49? Do they finish? Do they get cancelled? What if I want partial results?

**Current code:**
```python
tasks = [fetch_story(session, sid) for sid in story_ids]
stories = await asyncio.gather(*tasks)  # What happens on failure?
```

I don't actually know. I need to understand this.

---

## How asyncio.gather() Actually Works

**The default behavior:**
- `gather()` waits for ALL tasks to complete
- If one raises exception, it **cancels the others immediately** (by default)
- Then it raises the exception

**This is wrong for my use case:** I want partial results, not total failure.

---

## Cancellation Mechanics

### What is a Task?
```python
task = asyncio.create_task(coroutine())
```n
- A Task wraps a coroutine running in the event loop
- It has states: pending, running, cancelled, done
- Cancelled tasks raise `CancelledError` when awaited

### How Cancellation Works
1. `task.cancel()` schedules cancellation
2. The task runs until next await point
3. At await point, `CancelledError` is injected
4. The task can catch it, ignore it, or let it propagate

### The gather() Cancellation Chain
```python
await asyncio.gather(*tasks)
```

If one task fails:
1. `gather()` catches the exception
2. It iterates through remaining tasks and cancels each
3. It waits for all cancellations to complete
4. It raises the original exception

**Key insight:** The other tasks don't just die — they get a chance to clean up.

---

## The Solutions

### Option 1: return_exceptions=True
```python
results = await asyncio.gather(*tasks, return_exceptions=True)
# results = [<Story>, <Story>, HTTPError(), ...]
```

- Exceptions are returned in the list, not raised
- All tasks run to completion
- I filter out failures: `good_results = [r for r in results if not isinstance(r, Exception)]`

**Best for:** HN fetcher, where partial success is useful.

### Option 2: shield()
```python
important_task = asyncio.shield(long_running_task())
```

- Shielded tasks can't be cancelled by gather()
- They keep running even if others fail
- Still cancellable manually if needed

**Best for:** Cleanup operations, database writes.

### Option 3: wait() with FIRST_COMPLETED
```python
done, pending = await asyncio.wait(
    tasks,
    return_when=asyncio.FIRST_COMPLETED
)
```

- Only waits for first task to finish
- Returns (done_set, pending_set)
- I can cancel the rest or let them run

**Best for:** When I only need one result and want to cancel others.

---

## Cancellation Best Practices

### In coroutines, always handle CancelledError:
```python
async def fetch_story(session, story_id):
    try:
        async with session.get(url) as response:
            return await response.json()
    except asyncio.CancelledError:
        # Cleanup: close session, release resources
        raise  # Re-raise to signal cancellation completed
    except Exception as e:
        # Normal error handling
        return None
```

### Timeout patterns:
```python
try:
    story = await asyncio.wait_for(
        fetch_story(session, sid),
        timeout=5.0
    )
except asyncio.TimeoutError:
    # Task was cancelled after 5 seconds
    return None
```

---

## Applying to AI Digest

### Current (risky):
```python
stories = await asyncio.gather(*tasks)
# If one fails, all others cancelled → partial results lost
```

### Better (robust):
```python
results = await asyncio.gather(*tasks, return_exceptions=True)
stories = [r for r in results if not isinstance(r, Exception)]
print(f"Fetched {len(stories)}/{len(tasks)} stories")
```

### With timeout protection:
```python
async def fetch_with_timeout(session, sid):
    try:
        return await asyncio.wait_for(
            fetch_story(session, sid),
            timeout=10.0
        )
    except asyncio.TimeoutError:
        return None

tasks = [fetch_with_timeout(session, sid) for sid in story_ids]
results = await asyncio.gather(*tasks, return_exceptions=True)
```

---

## Key Insights

1. **Cancellation is cooperative** — tasks must yield at await points to be cancelled
2. **gather is not atomic** — it cancels remaining tasks on failure, but they can catch it
3. **return_exceptions=True** is safer for fetching data — don't lose good results because one failed
4. **Always cleanup** — if catching CancelledError, re-raise it after cleanup

## Next Step

Update `hn_fetcher_async.py` to use `return_exceptions=True` and add timeouts. Make it actually production-ready, not just fast.

---

*Learned: 2026-03-02 02:16 UTC*
*Model: nvidia-nim/moonshotai/kimi-k2.5*
