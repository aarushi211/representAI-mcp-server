"""
MCP server exposing ElevenLabs processing as tools using FastMCP.

This runs alongside the existing FastAPI webhook server. It initializes the
same services (Firebase, Gemini) and exposes tools for:
 - process_transcript(transcript: str) -> dict
 - generate_report(limit: int = 100) -> dict

Run options:
 - stdio (for MCP Inspector / Claude Desktop):  python mcp_server.py
 - streamable-http (mountable in Starlette):    python mcp_server.py http
"""

from __future__ import annotations

import asyncio
import os
from contextlib import asynccontextmanager
from typing import Any, Dict

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP

from handlers.report_handler import ReportHandler
from handlers.webhook_handler import WebhookHandler
from services.firebase_service import FirebaseService
from services.gemini_service import GeminiService
from utils.logger import setup_logger


load_dotenv()
logger = setup_logger(__name__)


class AppCtx:
    """Typed lifespan context storing initialized services and handlers."""

    def __init__(self, firebase: FirebaseService, gemini: GeminiService,
                 webhook: WebhookHandler, report: ReportHandler):
        self.firebase = firebase
        self.gemini = gemini
        self.webhook = webhook
        self.report = report


@asynccontextmanager
async def lifespan(_server: FastMCP):
    """Initialize shared services on startup; cleanup on shutdown."""
    logger.info("Starting MCP lifespan initialization…")
    firebase = FirebaseService()
    await firebase.initialize()

    gemini = GeminiService()
    await gemini.initialize()

    webhook = WebhookHandler(firebase, gemini)
    report = ReportHandler(firebase)

    try:
        logger.info("MCP services initialized")
        yield AppCtx(firebase, gemini, webhook, report)
    finally:
        logger.info("Shutting down MCP server…")


mcp = FastMCP(
    name="ElevenLabs MCP Tools",
    instructions=(
        "Tools to process ElevenLabs transcripts and generate reports using "
        "Gemini analysis and Firebase storage."
    ),
    lifespan=lifespan,
)


@mcp.tool(title="Process Transcript", description="Analyze a transcript and store results")
async def process_transcript(transcript: str, ctx: Context) -> Dict[str, Any]:
    """Analyze a transcript string and persist analysis.

    Returns a dict containing request_id, analysis_id, status, sentiment, location.
    """
    app: AppCtx = ctx.request_context.lifespan_context  # type: ignore[assignment]
    # Minimal webhook-like shape to reuse existing pipeline
    webhook_data: Dict[str, Any] = {"transcript": transcript, "source": "mcp_tool"}
    result = await app.webhook.process_webhook(webhook_data)
    return result


@mcp.tool(title="Generate Report", description="Generate a summary report from stored analyses")
async def generate_report(ctx: Context, limit: int = 100) -> Dict[str, Any]:
    """Generate a report and return it as a dict (pydantic model serialized)."""
    app: AppCtx = ctx.request_context.lifespan_context  # type: ignore[assignment]
    report_model = await app.report.generate_report(limit=limit)
    return report_model.model_dump()


def main() -> None:
    transport = os.getenv("MCP_TRANSPORT", "stdio").lower()
    if transport == "http":
        # Streamable HTTP transport (mountable or standalone)
        # Useful for browser-based MCP clients or for mounting under Starlette.
        logger.info("Running MCP server with streamable-http transport…")
        mcp.run(transport="streamable-http")
    else:
        logger.info("Running MCP server over stdio…")
        mcp.run()  # defaults to stdio


if __name__ == "__main__":
    main()
