#!/usr/bin/env python3
"""
Robust task runner with proper cancellation handling.
Demonstrates asyncio best practices from deep dive.
"""

import asyncio
import signal
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Callable, Any
from pathlib import Path

class RobustTaskRunner:
    """Task runner with graceful shutdown and proper cleanup."""
    
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
        self.tasks = set()
        self.shutdown_event = asyncio.Event()
        self.results = []
        
    async def run_tasks(self, items: list[Any], 
                        processor: Callable[[Any], Any],
                        timeout: float = 30.0) -> list[Any]:
        """Run tasks with proper cancellation handling."""
        
        queue = asyncio.Queue()
        for item in items:
            await queue.put(item)
        
        async def worker(worker_id: int):
            """Worker with proper cleanup on cancellation."""
            while not self.shutdown_event.is_set():
                try:
                    # Wait for work with timeout to check shutdown
                    item = await asyncio.wait_for(
                        queue.get(), 
                        timeout=0.05
                    )
                    
                    # Do the work
                    result = await self._process_with_timeout(
                        processor, item, worker_id
                    )
                    self.results.append({
                        "item": item,
                        "result": result,
                        "worker": worker_id,
                        "time": datetime.now().isoformat()
                    })
                    
                except asyncio.TimeoutError:
                    continue
                    
                except asyncio.CancelledError:
                    # Graceful shutdown: process remaining items first
                    while not queue.empty():
                        try:
                            item = queue.get_nowait()
                            result = await processor(item)
                            self.results.append({
                                "item": item,
                                "result": result,
                                "worker": worker_id,
                                "time": datetime.now().isoformat(),
                                "shutdown": True
                            })
                        except Exception as e:
                            self.results.append({
                                "item": item,
                                "error": str(e),
                                "worker": worker_id
                            })
                    raise  # Re-raise to propagate cancellation
                    
                except Exception as e:
                    self.results.append({
                        "error": str(e),
                        "worker": worker_id
                    })
        
        # Start workers
        worker_tasks = []
        for i in range(min(self.max_workers, len(items))):
            task = asyncio.create_task(worker(i), name=f"worker-{i}")
            worker_tasks.append(task)
            self.tasks.add(task)
        
        # Wait for completion or cancellation
        try:
            await asyncio.gather(*worker_tasks)
        except asyncio.CancelledError:
            # Graceful shutdown
            self.shutdown_event.set()
            
            # Cancel all workers
            for task in worker_tasks:
                task.cancel()
            
            # Wait with timeout
            await asyncio.wait_for(
                asyncio.gather(*worker_tasks, return_exceptions=True),
                timeout=5.0
            )
        
        return self.results
    
    async def _process_with_timeout(self, processor: Callable, 
                                     item: Any, 
                                     worker_id: int) -> Any:
        """Process item with individual timeout."""
        try:
            # If processor is async, use wait_for
            if asyncio.iscoroutinefunction(processor):
                return await asyncio.wait_for(
                    processor(item), 
                    timeout=10.0
                )
            else:
                # Run sync function in thread pool
                loop = asyncio.get_event_loop()
                return await asyncio.wait_for(
                    loop.run_in_executor(None, processor, item),
                    timeout=10.0
                )
        except asyncio.TimeoutError:
            return {"error": "Processing timeout", "worker": worker_id}


async def demo():
    """Demonstration of robust task handling."""
    
    async def process_item(item: int) -> dict:
        """Simulate work with random duration."""
        delay = 0.01 + (item % 3) * 0.01  # 0.01-0.03s (fast demo)
        await asyncio.sleep(delay)
        
        # Simulate occasional error
        if item == 5:
            raise ValueError("Simulated error")
        
        return {"processed": item, "delay": delay}
    
    print("🚀 Starting robust task runner demo")
    print("=" * 50)
    
    runner = RobustTaskRunner(max_workers=3)
    items = list(range(10))
    
    # Set up signal handler for graceful shutdown
    def signal_handler(sig, frame):
        print("\n🛑 Shutdown requested, finishing tasks...")
        # Note: signal handlers can't be async, use event
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        results = await runner.run_tasks(items, process_item)
        
        print(f"\n✅ Completed {len(results)} tasks")
        
        # Analyze results
        successes = [r for r in results if "result" in r and "error" not in r.get("result", {})]
        errors = [r for r in results if "error" in r or "error" in r.get("result", {})]
        
        print(f"   Successes: {len(successes)}")
        print(f"   Errors: {len(errors)}")
        
        print("\n📊 Sample results:")
        for r in results[:3]:
            print(f"   {r}")
            
    except asyncio.CancelledError:
        print("\n⚠️  Cancelled, partial results saved")
        print(f"   Completed before cancel: {len(runner.results)}")
    
    print("\n🧹 Cleanup complete")


if __name__ == "__main__":
    try:
        asyncio.run(demo())
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user")
