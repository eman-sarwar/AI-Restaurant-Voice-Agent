"""
Phase 0 Worker Entrypoint:
Connects to LiveKit RTC room and attaches n8n MCP Server for tool execution.
"""

import os
import logging
from livekit.agents import Agent, AgentSession, JobContext, WorkerOptions, cli
from livekit.agents.llm import mcp

from .config import load_config
from .providers import get_stt, get_tts, get_vad

logging.basicConfig(level=logging.INFO)


async def entrypoint(ctx: JobContext):
    await ctx.connect()

    cfg = load_config()
    language = "en"  # Default for Phase 0 smoke test

    mcp_url = os.getenv("N8N_MCP_URL", "http://localhost:5678/workflow")
    mcp_server = mcp.MCPServerHTTP(url=mcp_url)

    agent = Agent(
        instructions=(
            f"You are Sara, a phone ordering assistant for {cfg.restaurant_name}. "
            f"This is a Phase 0 wiring test — call the 'ping' tool when asked and report the result."
        ),
        mcp_servers=[mcp_server],
    )

    session = AgentSession(
        stt=get_stt(language, cfg),
        tts=get_tts(language, cfg),
        vad=get_vad(),
    )

    await session.start(agent=agent, room=ctx.room)


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))