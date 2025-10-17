"""
Webhook handler for processing ElevenLabs webhook data.
"""

import logging
from datetime import datetime
from typing import Dict, Any

from services.firebase_service import FirebaseService
from services.gemini_service import GeminiService
from utils.data_processor import extract_request_id

logger = logging.getLogger(__name__)


class WebhookHandler:
    """Handler for processing ElevenLabs webhook data."""
    
    def __init__(self, firebase_service: FirebaseService, gemini_service: GeminiService):
        self.firebase_service = firebase_service
        self.gemini_service = gemini_service
    
    async def process_webhook(self, webhook_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process incoming webhook data.
        
        Args:
            webhook_data: Raw webhook data from ElevenLabs
            
        Returns:
            Processing result with request_id and analysis_id
        """
        try:
            logger.info("Starting webhook processing")
            
            # Extract or generate request ID
            request_id = extract_request_id(webhook_data)
            logger.info(f"Processing webhook with request ID: {request_id}")
            
            # Analyze data with Gemini
            logger.info(f"Analyzing webhook data for request {request_id}")
            analysis_result = await self.gemini_service.analyze_webhook_data(webhook_data)
            logger.info(f"Analysis completed for request {request_id} - Sentiment: {analysis_result.get('sentiment')}")
            
            # Store result in Firebase
            analysis_id = await self.firebase_service.store_analysis(
                request_id=request_id,
                webhook_data=webhook_data,
                analysis_result=analysis_result
            )
            logger.info(f"Analysis stored with ID: {analysis_id}")
            
            return {
                "request_id": request_id,
                "analysis_id": analysis_id,
                "status": "completed",
                "processed_at": datetime.utcnow().isoformat(),
                "sentiment": analysis_result.get("sentiment"),
                "location": analysis_result.get("location")
            }
            
        except Exception as e:
            logger.error(f"Error processing webhook: {e}")
            raise
    
    async def validate_webhook_data(self, webhook_data: Dict[str, Any]) -> bool:
        """
        Validate incoming webhook data.
        
        Args:
            webhook_data: Webhook data to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            # Basic validation - check if data is not empty
            if not webhook_data or not isinstance(webhook_data, dict):
                logger.warning("Invalid webhook data: empty or not a dictionary")
                return False
            
            # Check for required fields (adjust based on ElevenLabs webhook format)
            # This is a basic check - you may need to adjust based on actual webhook format
            logger.info("Webhook data validation passed")
            return True
            
        except Exception as e:
            logger.error(f"Error validating webhook data: {e}")
            return False
    
    async def get_processing_status(self, request_id: str) -> Dict[str, Any]:
        """
        Get processing status for a specific request.
        
        Args:
            request_id: Request ID to check
            
        Returns:
            Processing status information
        """
        try:
            # This would typically query Firebase for the specific document
            # For now, return a basic status
            return {
                "request_id": request_id,
                "status": "completed",
                "message": "Request processed successfully"
            }
            
        except Exception as e:
            logger.error(f"Error getting processing status: {e}")
            return {
                "request_id": request_id,
                "status": "error",
                "message": str(e)
            }
