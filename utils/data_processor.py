"""
Data processing and cleaning utilities.
"""

import json
import re
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


def clean_gemini_response(response_text: str) -> Dict[str, Any]:
    """
    Clean Gemini API response by removing markdown, unwanted formatting,
    and ensuring valid JSON structure.
    """
    try:
        # Remove markdown code blocks
        cleaned = re.sub(r'```json\s*', '', response_text)
        cleaned = re.sub(r'```\s*', '', cleaned)
        
        # Remove any leading/trailing whitespace
        cleaned = cleaned.strip()
        
        # Try to extract JSON from the response
        json_match = re.search(r'\{.*\}', cleaned, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
        else:
            json_str = cleaned
        
        # Parse JSON
        parsed_data = json.loads(json_str)
        
        # Validate and clean the structure
        cleaned_data = validate_and_clean_analysis_data(parsed_data)
        
        return cleaned_data
        
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON from Gemini response: {e}")
        # Fallback: create a basic structure
        return create_fallback_analysis_data(response_text)
    except Exception as e:
        logger.error(f"Error cleaning Gemini response: {e}")
        return create_fallback_analysis_data(response_text)


def validate_and_clean_analysis_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and clean analysis data structure."""
    cleaned = {
        "location": None,
        "issue_specifics": None,
        "sentiment": "neutral",
        "metadata": {},
        "confidence_score": None,
        "key_insights": []
    }
    
    # Extract location
    if "location" in data:
        cleaned["location"] = str(data["location"]).strip() if data["location"] else None
    
    # Extract issue specifics
    if "issue_specifics" in data:
        cleaned["issue_specifics"] = str(data["issue_specifics"]).strip() if data["issue_specifics"] else None
    
    # Extract and validate sentiment
    if "sentiment" in data:
        sentiment = str(data["sentiment"]).lower().strip()
        if sentiment in ["positive", "negative", "neutral"]:
            cleaned["sentiment"] = sentiment
    
    # Extract confidence score
    if "confidence_score" in data:
        try:
            score = float(data["confidence_score"])
            if 0 <= score <= 1:
                cleaned["confidence_score"] = score
        except (ValueError, TypeError):
            pass
    
    # Extract key insights
    if "key_insights" in data:
        if isinstance(data["key_insights"], list):
            cleaned["key_insights"] = [str(insight).strip() for insight in data["key_insights"] if insight]
    
    # Store any additional metadata
    for key, value in data.items():
        if key not in cleaned and value is not None:
            cleaned["metadata"][key] = value
    
    return cleaned


def create_fallback_analysis_data(raw_text: str) -> Dict[str, Any]:
    """Create fallback analysis data when JSON parsing fails."""
    # Basic sentiment analysis based on keywords
    sentiment = "neutral"
    text_lower = raw_text.lower()
    
    positive_words = ["good", "great", "excellent", "positive", "happy", "satisfied"]
    negative_words = ["bad", "terrible", "awful", "negative", "angry", "disappointed"]
    
    positive_count = sum(1 for word in positive_words if word in text_lower)
    negative_count = sum(1 for word in negative_words if word in text_lower)
    
    if positive_count > negative_count:
        sentiment = "positive"
    elif negative_count > positive_count:
        sentiment = "negative"
    
    return {
        "location": None,
        "issue_specifics": raw_text[:500] if raw_text else None,  # Truncate for storage
        "sentiment": sentiment,
        "metadata": {"raw_response": raw_text},
        "confidence_score": 0.5,  # Default confidence
        "key_insights": []
    }


def extract_request_id(data: Dict[str, Any]) -> str:
    """Extract or generate a request ID from webhook data."""
    # Try to find existing request ID
    for key in ["request_id", "id", "webhook_id", "event_id"]:
        if key in data and data[key]:
            return str(data[key])
    
    # Generate a new ID based on timestamp and content hash
    import hashlib
    import time
    
    content_str = str(data)
    content_hash = hashlib.md5(content_str.encode()).hexdigest()[:8]
    timestamp = int(time.time())
    
    return f"req_{timestamp}_{content_hash}"


def sanitize_for_firestore(data: Dict[str, Any]) -> Dict[str, Any]:
    """Sanitize data for Firestore storage."""
    def sanitize_value(value):
        if isinstance(value, dict):
            return {k: sanitize_value(v) for k, v in value.items()}
        elif isinstance(value, list):
            return [sanitize_value(item) for item in value]
        elif isinstance(value, str):
            # Remove any potential problematic characters
            return value.replace('\x00', '').replace('\r', '')
        else:
            return value
    
    return sanitize_value(data)
