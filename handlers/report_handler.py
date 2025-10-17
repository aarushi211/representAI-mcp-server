"""
Report handler for generating summary reports from stored data.
"""

import logging
from datetime import datetime
from typing import Dict, Any, List
from collections import Counter

from services.firebase_service import FirebaseService
from models.schemas import ReportResponse

logger = logging.getLogger(__name__)


class ReportHandler:
    """Handler for generating reports from stored analysis data."""
    
    def __init__(self, firebase_service: FirebaseService):
        self.firebase_service = firebase_service
    
    async def generate_report(self, limit: int = 100) -> ReportResponse:
        """
        Generate a comprehensive report from stored data.
        
        Args:
            limit: Maximum number of entries to include in the report
            
        Returns:
            ReportResponse with summary statistics and data
        """
        try:
            logger.info("Generating report from stored data")
            
            # Get all stored analyses
            analyses = await self.firebase_service.get_all_analyses(limit=limit)
            
            if not analyses:
                logger.info("No analyses found for report generation")
                return self._create_empty_report()
            
            # Process data for report
            report_data = self._process_analyses_for_report(analyses)
            
            # Create report response
            report = ReportResponse(
                success=True,
                total_entries=len(analyses),
                sentiment_summary=report_data["sentiment_summary"],
                issue_categories=report_data["issue_categories"],
                location_summary=report_data["location_summary"],
                generated_at=datetime.utcnow(),
                entries=analyses
            )
            
            logger.info(f"Report generated successfully with {len(analyses)} entries")
            return report
            
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            return self._create_error_report(str(e))
    
    def _process_analyses_for_report(self, analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Process analyses data for report generation."""
        sentiment_counts = Counter()
        issue_categories = Counter()
        location_counts = Counter()
        
        for analysis in analyses:
            analysis_result = analysis.get("analysis_result", {})
            
            # Count sentiments
            sentiment = analysis_result.get("sentiment", "neutral")
            sentiment_counts[sentiment] += 1
            
            # Count issue categories (based on issue_specifics)
            issue_specifics = analysis_result.get("issue_specifics", "")
            if issue_specifics:
                # Simple categorization based on keywords
                category = self._categorize_issue(issue_specifics)
                issue_categories[category] += 1
            
            # Count locations
            location = analysis_result.get("location")
            if location:
                location_counts[location] += 1
        
        return {
            "sentiment_summary": dict(sentiment_counts),
            "issue_categories": dict(issue_categories),
            "location_summary": dict(location_counts)
        }
    
    def _categorize_issue(self, issue_text: str) -> str:
        """Categorize issue based on text content."""
        text_lower = issue_text.lower()
        
        # Define categories and their keywords
        categories = {
            "technical": ["error", "bug", "technical", "system", "api", "server"],
            "billing": ["billing", "payment", "charge", "cost", "price", "subscription"],
            "quality": ["quality", "audio", "voice", "sound", "clarity", "pronunciation"],
            "support": ["support", "help", "assistance", "question", "inquiry"],
            "feature": ["feature", "functionality", "capability", "enhancement", "improvement"],
            "general": ["general", "other", "miscellaneous"]
        }
        
        # Find matching category
        for category, keywords in categories.items():
            if any(keyword in text_lower for keyword in keywords):
                return category
        
        return "general"
    
    def _create_empty_report(self) -> ReportResponse:
        """Create an empty report when no data is available."""
        return ReportResponse(
            success=True,
            total_entries=0,
            sentiment_summary={},
            issue_categories={},
            location_summary={},
            generated_at=datetime.utcnow(),
            entries=[]
        )
    
    def _create_error_report(self, error_message: str) -> ReportResponse:
        """Create an error report when generation fails."""
        return ReportResponse(
            success=False,
            total_entries=0,
            sentiment_summary={},
            issue_categories={},
            location_summary={},
            generated_at=datetime.utcnow(),
            entries=[]
        )
    
    async def generate_sentiment_report(self) -> Dict[str, Any]:
        """Generate a detailed sentiment analysis report."""
        try:
            analyses = await self.firebase_service.get_all_analyses()
            
            sentiment_data = {
                "positive": [],
                "negative": [],
                "neutral": []
            }
            
            for analysis in analyses:
                sentiment = analysis.get("analysis_result", {}).get("sentiment", "neutral")
                if sentiment in sentiment_data:
                    sentiment_data[sentiment].append(analysis)
            
            return {
                "success": True,
                "sentiment_breakdown": {
                    sentiment: len(entries) for sentiment, entries in sentiment_data.items()
                },
                "detailed_data": sentiment_data,
                "generated_at": datetime.utcnow()
            }
            
        except Exception as e:
            logger.error(f"Error generating sentiment report: {e}")
            return {
                "success": False,
                "error": str(e),
                "generated_at": datetime.utcnow()
            }
    
    async def generate_location_report(self) -> Dict[str, Any]:
        """Generate a location-based analysis report."""
        try:
            analyses = await self.firebase_service.get_all_analyses()
            
            location_data = {}
            
            for analysis in analyses:
                location = analysis.get("analysis_result", {}).get("location")
                if location:
                    if location not in location_data:
                        location_data[location] = []
                    location_data[location].append(analysis)
            
            return {
                "success": True,
                "location_breakdown": {
                    location: len(entries) for location, entries in location_data.items()
                },
                "detailed_data": location_data,
                "generated_at": datetime.utcnow()
            }
            
        except Exception as e:
            logger.error(f"Error generating location report: {e}")
            return {
                "success": False,
                "error": str(e),
                "generated_at": datetime.utcnow()
            }
