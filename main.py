"""
Main FastMCP server application for ElevenLabs webhook processing.
"""

import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

from services.firebase_service import FirebaseService
from services.gemini_service import GeminiService
from handlers.webhook_handler import WebhookHandler
from handlers.report_handler import ReportHandler
from utils.logger import setup_logger
from models.schemas import WebhookResponse, ReportResponse

# Load environment variables
load_dotenv()

# Setup logging
logger = setup_logger(__name__)

# Global services
firebase_service = None
gemini_service = None
webhook_handler = None
report_handler = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown."""
    global firebase_service, gemini_service, webhook_handler, report_handler
    
    logger.info("Starting ElevenLabs MCP Server...")
    
    try:
        # Initialize services
        firebase_service = FirebaseService()
        await firebase_service.initialize()
        
        gemini_service = GeminiService()
        await gemini_service.initialize()
        
        # Initialize handlers
        webhook_handler = WebhookHandler(firebase_service, gemini_service)
        report_handler = ReportHandler(firebase_service)
        
        logger.info("All services initialized successfully")
        yield
        
    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
        raise
    finally:
        logger.info("Shutting down ElevenLabs MCP Server...")


# Create FastAPI app
app = FastAPI(
    title="ElevenLabs Webhook MCP Server",
    description="Processes ElevenLabs webhooks with Gemini AI analysis and Firebase storage",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "elevenlabs-mcp-server"}


@app.post("/webhook/elevenlabs", response_model=WebhookResponse)
async def handle_elevenlabs_webhook(request: Request):
    """Handle incoming ElevenLabs webhook data."""
    try:
        if not webhook_handler:
            raise HTTPException(status_code=503, detail="Webhook handler not initialized")
        
        # Get raw request data
        webhook_data = await request.json()
        
        # Process webhook
        result = await webhook_handler.process_webhook(webhook_data)
        
        return WebhookResponse(
            success=True,
            message="Webhook processed successfully",
            request_id=result.get("request_id"),
            analysis_id=result.get("analysis_id")
        )
        
    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/report", response_model=ReportResponse)
async def generate_report():
    """Generate summary report from stored data."""
    try:
        if not report_handler:
            raise HTTPException(status_code=503, detail="Report handler not initialized")
        
        report = await report_handler.generate_report()
        return report
        
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "False").lower() == "true"
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info"
    )
