import asyncio
import pytest

from app.agent import AgentRuntime, AgentTask


def test_approval_id_is_single_use_under_concurrent_requests(monkeypatch):
    async def scenario():
        runtime = AgentRuntime()
        started = asyncio.Event()
        release = asyncio.Event()
        calls = 0

        async def slow_execute(name, arguments):
            nonlocal calls
            calls += 1
            started.set()
            await release.wait()
            return {"ok": True}

        async def do_not_advance(task):
            return None

        runtime._advance = do_not_advance
        task = AgentTask(
            id="task-1",
            task="Open calculator",
            messages=[],
            status="waiting_approval",
            pending_action={
                "approval_id": "approval-1",
                "tool": "computer_launch_app",
                "arguments": {"app_id": "calculator"},
                "call_id": "call-1",
                "summary": "Launch calculator",
            },
        )
        runtime.tasks[task.id] = task
        monkeypatch.setattr("app.agent.execute_tool", slow_execute)

        first = asyncio.create_task(runtime.approve(task.id, "approval-1"))
        await started.wait()
        with pytest.raises(ValueError, match="No action is waiting"):
            await runtime.approve(task.id, "approval-1")
        release.set()
        await first
        assert calls == 1
        assert task.pending_action is None

    asyncio.run(scenario())
