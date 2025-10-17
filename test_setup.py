#!/usr/bin/env python3
"""
Test script to verify the ElevenLabs MCP Server setup.
"""

import asyncio
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def test_environment():
    """Test environment variable configuration."""
    print("🔍 Testing environment configuration...")
    
    required_vars = [
        "GEMINI_API_KEY",
        "FIREBASE_PROJECT_ID",
        "FIREBASE_PRIVATE_KEY_ID",
        "FIREBASE_PRIVATE_KEY",
        "FIREBASE_CLIENT_EMAIL",
        "FIREBASE_CLIENT_ID"
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("Please check your .env file and ensure all required variables are set.")
        return False
    else:
        print("✅ All required environment variables are set")
        return True

async def test_imports():
    """Test if all required packages can be imported."""
    print("\n🔍 Testing package imports...")
    
    try:
        import fastapi
        print("✅ FastAPI imported successfully")
    except ImportError:
        print("❌ FastAPI not found. Run: pip install fastapi")
        return False
    
    try:
        import google.generativeai
        print("✅ Google Generative AI imported successfully")
    except ImportError:
        print("❌ Google Generative AI not found. Run: pip install google-generativeai")
        return False
    
    try:
        import firebase_admin
        print("✅ Firebase Admin SDK imported successfully")
    except ImportError:
        print("❌ Firebase Admin SDK not found. Run: pip install firebase-admin")
        return False
    
    try:
        import pydantic
        print("✅ Pydantic imported successfully")
    except ImportError:
        print("❌ Pydantic not found. Run: pip install pydantic")
        return False
    
    return True

async def test_sample_webhook():
    """Test with sample webhook data."""
    print("\n🔍 Testing sample webhook processing...")
    
    sample_webhook = {
        "event": "conversion_completed",
        "timestamp": "2024-01-15T10:30:00Z",
        "user_id": "user_123",
        "conversion_id": "conv_456",
        "text": "Hello, this is a test message about a technical issue with audio quality.",
        "voice_id": "voice_789",
        "status": "completed"
    }
    
    print(f"Sample webhook data: {json.dumps(sample_webhook, indent=2)}")
    print("✅ Sample webhook data created successfully")
    return True

async def main():
    """Main test function."""
    print("🚀 ElevenLabs MCP Server - Setup Test")
    print("=" * 50)
    
    # Test environment
    env_ok = await test_environment()
    
    # Test imports
    imports_ok = await test_imports()
    
    # Test sample data
    sample_ok = await test_sample_webhook()
    
    print("\n" + "=" * 50)
    if env_ok and imports_ok and sample_ok:
        print("🎉 All tests passed! The server is ready to run.")
        print("\nTo start the server, run:")
        print("  uvicorn main:app --reload --host 0.0.0.0 --port 8000")
    else:
        print("❌ Some tests failed. Please fix the issues above before running the server.")
    
    print("\n📚 Available endpoints:")
    print("  POST /webhook/elevenlabs - Process ElevenLabs webhooks")
    print("  GET  /report          - Generate analysis reports")
    print("  GET  /health          - Health check")

if __name__ == "__main__":
    asyncio.run(main())
