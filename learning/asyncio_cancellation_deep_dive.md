# Python Asyncio Cancellation - Deep Dive

## The Problem

Asyncio tasks can hang or leave resources uncleaned when cancelled improperly. Common issues:
- `asyncio.CancelledError` not being caught
- Resource leaks (connections, file handles)
- Tasks that ignore cancellation
- Cleanup code that never runs

## The Core Issue

```python
# BAD: Cleanup might not run
task.cancel()
await task  # Might raise CancelledError before cleanup

# GOOD: Structured cleanup
async def worker():
    try:
        while True:
            await do_work()
    except asyncio.CancelledError:
        # Cleanup here
        await cleanup()
        raise  # Must re-raise!
```

## Key Patterns

### Pattern 1: shield() for Critical Cleanup

```python
async def critical_operation():
    try:
        await some_work()
    except asyncio.CancelledError:
        # Shield prevents this from being cancelled during cleanup
        await asyncio.shield(save_state())
        raise
```

### Pattern 2: TaskGroup (Python 3.11+)

```python
async with asyncio.TaskGroup() as tg:
    tg.create_task(worker1())
    tg.create_task(worker2())
# All tasks complete or fail together
# Automatic cancellation of remaining on error
```

### Pattern 3: Timeout with Cleanup

```python
async def with_timeout():
    try:
        await asyncio.wait_for(work(), timeout=5.0)
    except asyncio.TimeoutError:
        await cleanup()
```

### Pattern 4: Graceful Shutdown

```python
async def main():
    tasks = set()
    
    async def shutdown():
        # Cancel all tasks
        for task in tasks:
            task.cancel()
        # Wait with timeout
        await asyncio.gather(*tasks, return_exceptions=True)
    
    try:
        await asyncio.gather(*tasks)
    finally:
        await shutdown()
```

## Common Mistakes

### Mistake 1: Swallowing CancelledError

```python
# BAD - Task appears to complete normally
try:
    await work()
except Exception:  # Catches CancelledError!
    pass

# GOOD - Explicit handling
try:
    await work()
except asyncio.CancelledError:
    raise  # Always re-raise
except Exception as e:
    logger.error(f"Work failed: {e}")
```

### Mistake 2: Not Cleaning Up in Finally

```python
# BAD - Connection might leak
conn = await get_connection()
await work(conn)  # CancelledError here, no cleanup
conn.close()

# GOOD - Guaranteed cleanup
conn = None
try:
    conn = await get_connection()
    await work(conn)
finally:
    if conn:
        conn.close()
```

### Mistake 3: Ignoring Gather Return Exceptions

```python
# BAD - Exceptions lost
await asyncio.gather(*tasks, return_exceptions=True)

# GOOD - Handle exceptions
results = await asyncio.gather(*tasks, return_exceptions=True)
for result in results:
    if isinstance(result, Exception):
        logger.error(f"Task failed: {result}")
```

## Practical Example: Robust Worker Pool

```python
import asyncio
from contextlib import asynccontextmanager

@asynccontextmanager
async def worker_pool(num_workers: int):
    """A robust worker pool with graceful shutdown."""
    queue = asyncio.Queue()
    tasks = set()
    shutdown_event = asyncio.Event()
    
    async def worker(i: int):
        while not shutdown_event.is_set():
            try:
                # Use wait_for to allow checking shutdown_event
                item = await asyncio.wait_for(
                    queue.get(), 
                    timeout=0.1
                )
                await process_item(item)
            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                if queue.qsize() > 0:
                    # Process remaining items before exit
                    while not queue.empty():
                        item = queue.get_nowait()
                        await process_item(item)
                raise
    
    # Start workers
    for i in range(num_workers):
        task = asyncio.create_task(worker(i), name=f"worker-{i}")
        tasks.add(task)
    
    try:
        yield queue
    finally:
        # Graceful shutdown
        shutdown_event.set()
        
        # Cancel all tasks
        for task in tasks:
            task.cancel()
        
        # Wait with timeout
        await asyncio.gather(*tasks, return_exceptions=True)

# Usage
async def main():
    async with worker_pool(4) as queue:
        for i in range(100):
            await queue.put(i)
```

## Key Takeaways

1. **Always re-raise CancelledError** - Don't swallow it
2. **Use try/finally for cleanup** - Not just except blocks
3. **Shield critical cleanup** - Use `asyncio.shield()` when needed
4. **Handle gather exceptions** - Check return values
5. **Use TaskGroup when possible** - Cleaner cancellation semantics

## Application to Current Code

The `irc_digest.py` fetch loop could benefit from:
- Timeout handling for network requests
- Graceful shutdown on SIGTERM
- Connection cleanup for IRC sockets

## References

- PEP 3156: Asyncio initial spec
- Python 3.11 TaskGroup improvements
- "Asyncio: We Did It Wrong" - Yourdaemon CEO talk
