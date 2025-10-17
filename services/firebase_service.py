"""
Firebase Firestore service for data storage and retrieval.
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
import firebase_admin
from firebase_admin import credentials, firestore
from google.cloud.firestore_v1.base_query import FieldFilter

from models.schemas import StoredDocument, AnalysisResult
from utils.data_processor import sanitize_for_firestore

logger = logging.getLogger(__name__)


class FirebaseService:
    """Service for interacting with Firebase Firestore."""
    
    def __init__(self):
        self.project_id = os.getenv("FIREBASE_PROJECT_ID")
        self.db = None
        self.collection_name = "analysis_reports"
        
    async def initialize(self):
        """Initialize Firebase service."""
        if not self.project_id:
            raise ValueError("FIREBASE_PROJECT_ID environment variable is required")
        
        try:
            # Initialize Firebase Admin SDK
            if not firebase_admin._apps:
                # Create credentials from environment variables
                cred = credentials.Certificate({
                    "type": "service_account",
                    "project_id": self.project_id,
                    "private_key_id": os.getenv("FIREBASE_PRIVATE_KEY_ID"),
                    "private_key": os.getenv("FIREBASE_PRIVATE_KEY").replace('\\n', '\n'),
                    "client_email": os.getenv("FIREBASE_CLIENT_EMAIL"),
                    "client_id": os.getenv("FIREBASE_CLIENT_ID"),
                    "auth_uri": os.getenv("FIREBASE_AUTH_URI", "https://accounts.google.com/o/oauth2/auth"),
                    "token_uri": os.getenv("FIREBASE_TOKEN_URI", "https://oauth2.googleapis.com/token"),
                })
                
                firebase_admin.initialize_app(cred)
            
            # Initialize Firestore client
            self.db = firestore.client()
            
            logger.info("Firebase service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Firebase service: {e}")
            raise
    
    async def store_analysis(self, request_id: str, webhook_data: Dict[str, Any], 
                           analysis_result: Dict[str, Any]) -> str:
        """
        Store analysis result in Firestore.
        
        Args:
            request_id: Unique identifier for the request
            webhook_data: Original webhook data
            analysis_result: Analysis result from Gemini
            
        Returns:
            Document ID of the stored document
        """
        try:
            # Create document data
            document_data = {
                "request_id": request_id,
                "timestamp": datetime.utcnow(),
                "original_data": sanitize_for_firestore(webhook_data),
                "analysis_result": sanitize_for_firestore(analysis_result),
                "processing_status": "completed",
                "created_at": datetime.utcnow()
            }
            
            # Store in Firestore
            doc_ref = self.db.collection(self.collection_name).document()
            doc_ref.set(document_data)
            
            doc_id = doc_ref.id
            logger.info(f"Successfully stored analysis with document ID: {doc_id}")
            
            return doc_id
            
        except Exception as e:
            logger.error(f"Error storing analysis in Firebase: {e}")
            raise
    
    async def get_all_analyses(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Retrieve all stored analyses from Firestore.
        
        Args:
            limit: Maximum number of documents to retrieve
            
        Returns:
            List of analysis documents
        """
        try:
            query = self.db.collection(self.collection_name).order_by("created_at", direction=firestore.Query.DESCENDING)
            
            if limit:
                query = query.limit(limit)
            
            docs = query.stream()
            
            analyses = []
            for doc in docs:
                doc_data = doc.to_dict()
                doc_data["document_id"] = doc.id
                analyses.append(doc_data)
            
            logger.info(f"Retrieved {len(analyses)} analysis documents")
            return analyses
            
        except Exception as e:
            logger.error(f"Error retrieving analyses from Firebase: {e}")
            raise
    
    async def get_analyses_by_sentiment(self, sentiment: str) -> List[Dict[str, Any]]:
        """
        Retrieve analyses filtered by sentiment.
        
        Args:
            sentiment: Sentiment to filter by (positive, negative, neutral)
            
        Returns:
            List of matching analysis documents
        """
        try:
            query = (self.db.collection(self.collection_name)
                    .where(filter=FieldFilter("analysis_result.sentiment", "==", sentiment))
                    .order_by("created_at", direction=firestore.Query.DESCENDING))
            
            docs = query.stream()
            
            analyses = []
            for doc in docs:
                doc_data = doc.to_dict()
                doc_data["document_id"] = doc.id
                analyses.append(doc_data)
            
            logger.info(f"Retrieved {len(analyses)} analyses with sentiment: {sentiment}")
            return analyses
            
        except Exception as e:
            logger.error(f"Error retrieving analyses by sentiment: {e}")
            raise
    
    async def get_analyses_by_location(self, location: str) -> List[Dict[str, Any]]:
        """
        Retrieve analyses filtered by location.
        
        Args:
            location: Location to filter by
            
        Returns:
            List of matching analysis documents
        """
        try:
            query = (self.db.collection(self.collection_name)
                    .where(filter=FieldFilter("analysis_result.location", "==", location))
                    .order_by("created_at", direction=firestore.Query.DESCENDING))
            
            docs = query.stream()
            
            analyses = []
            for doc in docs:
                doc_data = doc.to_dict()
                doc_data["document_id"] = doc.id
                analyses.append(doc_data)
            
            logger.info(f"Retrieved {len(analyses)} analyses for location: {location}")
            return analyses
            
        except Exception as e:
            logger.error(f"Error retrieving analyses by location: {e}")
            raise
    
    async def delete_analysis(self, document_id: str) -> bool:
        """
        Delete an analysis document.
        
        Args:
            document_id: ID of the document to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.db.collection(self.collection_name).document(document_id).delete()
            logger.info(f"Successfully deleted analysis document: {document_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting analysis document: {e}")
            return False
    
    async def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the stored analyses.
        
        Returns:
            Dictionary with collection statistics
        """
        try:
            # Get all documents
            docs = self.db.collection(self.collection_name).stream()
            
            total_count = 0
            sentiment_counts = {"positive": 0, "negative": 0, "neutral": 0}
            location_counts = {}
            
            for doc in docs:
                total_count += 1
                doc_data = doc.to_dict()
                
                # Count sentiments
                analysis_result = doc_data.get("analysis_result", {})
                sentiment = analysis_result.get("sentiment", "neutral")
                if sentiment in sentiment_counts:
                    sentiment_counts[sentiment] += 1
                
                # Count locations
                location = analysis_result.get("location")
                if location:
                    location_counts[location] = location_counts.get(location, 0) + 1
            
            return {
                "total_documents": total_count,
                "sentiment_distribution": sentiment_counts,
                "location_distribution": location_counts,
                "last_updated": datetime.utcnow()
            }
            
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            raise
    
    async def health_check(self) -> bool:
        """Check if Firebase service is healthy."""
        try:
            if not self.db:
                return False
            
            # Simple test query
            test_query = self.db.collection(self.collection_name).limit(1)
            list(test_query.stream())
            return True
            
        except Exception as e:
            logger.error(f"Firebase health check failed: {e}")
            return False
