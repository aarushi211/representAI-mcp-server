"""
Gemini AI service for analyzing webhook data.
"""

import os
import json
import logging
from typing import Dict, Any, Optional
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from models.schemas import GeminiRequest, GeminiResponse
from utils.data_processor import clean_gemini_response

logger = logging.getLogger(__name__)


class GeminiService:
    """Service for interacting with Google's Gemini AI API."""
    
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model_name = "gemini-2.5-flash-lite"
        self.model = None
        
    async def initialize(self):
        """Initialize the Gemini service."""
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.model_name)
            logger.info("Gemini service initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini service: {e}")
            raise
    
    async def analyze_webhook_data(self, webhook_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze webhook data using Gemini AI.
        
        Args:
            webhook_data: The webhook data to analyze
            
        Returns:
            Cleaned analysis results
        """
        try:
            # Create analysis prompt
            prompt = self._create_analysis_prompt(webhook_data)
            
            # Generate analysis
            response = await self._generate_analysis(prompt)
            
            # Clean and validate response
            cleaned_result = clean_gemini_response(response)
            
            logger.info(f"Successfully analyzed webhook data with sentiment: {cleaned_result.get('sentiment')}")
            return cleaned_result
            
        except Exception as e:
            logger.error(f"Error analyzing webhook data: {e}")
            # Return fallback analysis
            return self._create_fallback_analysis(webhook_data)
    
    def _create_analysis_prompt(self, webhook_data: Dict[str, Any]) -> str:
        """Create a structured prompt for Gemini analysis."""
        # Extract transcript/text content for focused analysis
        transcript_text = self._extract_transcript_content(webhook_data)
        
        if transcript_text:
            # Focus analysis on transcript content
            prompt = f"""
Please analyze the following transcript text from ElevenLabs and extract key insights. 
Return your analysis as a JSON object with the following structure:

{{
    "location": "extracted location if applicable, or null",
    "issue_specifics": "specific details about any issues mentioned",
    "sentiment": "positive, negative, or neutral",
    "confidence_score": "confidence score between 0 and 1",
    "key_insights": ["list of key insights"],
    "metadata": {{
        "transcript_length": {len(transcript_text)},
        "analysis_focus": "transcript_content"
    }}
}}

Transcript Text:
{transcript_text}

Please focus on:
1. Identifying any geographical location mentioned in the transcript
2. Extracting specific issues or problems discussed
3. Determining overall sentiment (positive, negative, neutral) of the content
4. Providing confidence in your analysis
5. Listing key insights from the transcript

Return only valid JSON, no additional text or markdown formatting.
"""
        else:
            # Fallback to analyzing entire webhook data
            data_str = json.dumps(webhook_data, indent=2)
            prompt = f"""
Please analyze the following webhook data from ElevenLabs and extract key insights. 
Return your analysis as a JSON object with the following structure:

{{
    "location": "extracted location if applicable, or null",
    "issue_specifics": "specific details about any issues mentioned",
    "sentiment": "positive, negative, or neutral",
    "confidence_score": "confidence score between 0 and 1",
    "key_insights": ["list of key insights"],
    "metadata": {{
        "analysis_focus": "full_webhook_data"
    }}
}}

Webhook Data:
{data_str}

Please focus on:
1. Identifying any geographical location mentioned
2. Extracting specific issues or problems
3. Determining overall sentiment (positive, negative, neutral)
4. Providing confidence in your analysis
5. Listing key insights from the data

Return only valid JSON, no additional text or markdown formatting.
"""
        return prompt
    
    def _extract_transcript_content(self, webhook_data: Dict[str, Any]) -> Optional[str]:
        """
        Extract transcript/text content from ElevenLabs webhook data.
        
        Args:
            webhook_data: Webhook data from ElevenLabs
            
        Returns:
            Extracted transcript text or None if not found
        """
        # Common field names for transcript/text content in ElevenLabs webhooks
        transcript_fields = [
            'transcript', 'text', 'content', 'message', 'speech_text',
            'audio_text', 'converted_text', 'transcription', 'voice_text',
            'speech_content', 'audio_content', 'conversion_text'
        ]
        
        # Try to find transcript in common fields
        for field in transcript_fields:
            if field in webhook_data and webhook_data[field]:
                transcript = str(webhook_data[field]).strip()
                if transcript:
                    logger.info(f"Found transcript in field '{field}': {len(transcript)} characters")
                    return transcript
        
        # Check nested objects for transcript content
        for key, value in webhook_data.items():
            if isinstance(value, dict):
                nested_transcript = self._extract_transcript_content(value)
                if nested_transcript:
                    return nested_transcript
        
        # Check arrays for transcript content
        for key, value in webhook_data.items():
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        nested_transcript = self._extract_transcript_content(item)
                        if nested_transcript:
                            return nested_transcript
                    elif isinstance(item, str) and item.strip():
                        # Check if this looks like transcript content
                        if len(item.strip()) > 10:  # Reasonable minimum length
                            logger.info(f"Found potential transcript in array field '{key}': {len(item)} characters")
                            return item.strip()
        
        logger.warning("No transcript content found in webhook data")
        return None
    
    async def _generate_analysis(self, prompt: str) -> str:
        """Generate analysis using Gemini API."""
        try:
            # Configure safety settings to be more permissive
            safety_settings = {
                HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
            }
            
            # Generate content
            response = self.model.generate_content(
                prompt,
                safety_settings=safety_settings,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=1000,
                )
            )
            
            if response.text:
                return response.text
            else:
                raise ValueError("Empty response from Gemini API")
                
        except Exception as e:
            logger.error(f"Error generating analysis with Gemini: {e}")
            raise
    
    def _create_fallback_analysis(self, webhook_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create fallback analysis when Gemini API fails."""
        logger.warning("Using fallback analysis due to API failure")
        
        # Basic analysis based on data content
        data_str = str(webhook_data).lower()
        
        sentiment = "neutral"
        if any(word in data_str for word in ["error", "failed", "issue", "problem"]):
            sentiment = "negative"
        elif any(word in data_str for word in ["success", "completed", "good"]):
            sentiment = "positive"
        
        return {
            "location": None,
            "issue_specifics": "Analysis failed - using fallback",
            "sentiment": sentiment,
            "confidence_score": 0.3,
            "key_insights": ["Fallback analysis used due to API failure"],
            "metadata": {
                "fallback": True,
                "original_data_keys": list(webhook_data.keys())
            }
        }
    
    async def health_check(self) -> bool:
        """Check if Gemini service is healthy."""
        try:
            if not self.model:
                return False
            
            # Simple test request
            test_response = self.model.generate_content("Hello")
            return test_response.text is not None
            
        except Exception as e:
            logger.error(f"Gemini health check failed: {e}")
            return False
