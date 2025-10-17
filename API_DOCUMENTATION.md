# ElevenLabs MCP Server API Documentation

## Overview

This FastMCP server processes ElevenLabs webhook data, analyzes it using Google's Gemini AI, and stores the results in Firebase Firestore. It also provides reporting capabilities to generate insights from the stored data.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, no authentication is required. In production, consider implementing API key authentication or OAuth.

## Endpoints

### 1. Health Check

**GET** `/health`

Check if the server is running and healthy.

**Response:**

```json
{
  "status": "healthy",
  "service": "elevenlabs-mcp-server"
}
```

### 2. Webhook Handler

**POST** `/webhook/elevenlabs`

Process incoming webhook data from ElevenLabs.

**Request Body:**

```json
{
  "event": "conversion_completed",
  "timestamp": "2024-01-15T10:30:00Z",
  "user_id": "user_123",
  "conversion_id": "conv_456",
  "text": "Hello, this is a test message about a technical issue.",
  "voice_id": "voice_789",
  "status": "completed"
}
```

**Response:**

```json
{
  "success": true,
  "message": "Webhook processed successfully",
  "request_id": "req_1705312200_abc12345",
  "analysis_id": "firebase_document_id"
}
```

**Error Response:**

```json
{
  "detail": "Internal server error: Error message"
}
```

### 3. Report Generation

**GET** `/report`

Generate a comprehensive report from all stored analysis data.

**Query Parameters:**

- `limit` (optional): Maximum number of entries to include (default: 100)

**Response:**

```json
{
  "success": true,
  "total_entries": 25,
  "sentiment_summary": {
    "positive": 10,
    "negative": 8,
    "neutral": 7
  },
  "issue_categories": {
    "technical": 12,
    "billing": 5,
    "quality": 6,
    "support": 2
  },
  "location_summary": {
    "New York": 8,
    "California": 6,
    "Texas": 4,
    "Florida": 3
  },
  "generated_at": "2024-01-15T10:30:00Z",
  "entries": [
    {
      "document_id": "doc_123",
      "request_id": "req_1705312200_abc12345",
      "timestamp": "2024-01-15T10:30:00Z",
      "analysis_result": {
        "location": "New York",
        "issue_specifics": "Audio quality issues reported",
        "sentiment": "negative",
        "confidence_score": 0.85,
        "key_insights": ["Audio quality", "Technical issue"],
        "metadata": {}
      },
      "processing_status": "completed",
      "created_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

## Data Models

### Analysis Result

The Gemini AI analysis returns structured data with the following fields:

```json
{
  "location": "string | null",
  "issue_specifics": "string | null",
  "sentiment": "positive | negative | neutral",
  "confidence_score": "number (0-1)",
  "key_insights": ["string"],
  "metadata": {
    "additional_fields": "any"
  }
}
```

### Stored Document

Documents stored in Firebase Firestore have this structure:

```json
{
  "request_id": "string",
  "timestamp": "ISO 8601 datetime",
  "original_data": "object",
  "analysis_result": "AnalysisResult object",
  "processing_status": "completed | failed | processing",
  "created_at": "ISO 8601 datetime"
}
```

## Error Handling

The API uses standard HTTP status codes:

- `200 OK`: Successful request
- `400 Bad Request`: Invalid request data
- `500 Internal Server Error`: Server-side error
- `503 Service Unavailable`: Service not initialized

Error responses include a `detail` field with the error message.

## Rate Limiting

Currently, no rate limiting is implemented. Consider implementing rate limiting for production use.

## Webhook Processing Flow

1. **Receive Webhook**: POST request to `/webhook/elevenlabs`
2. **Extract Request ID**: Generate or extract unique identifier
3. **Analyze with Gemini**: Send data to Gemini AI for analysis
4. **Clean Response**: Process and validate Gemini response
5. **Store in Firebase**: Save analysis result to Firestore
6. **Return Response**: Send confirmation with IDs

## Report Generation Flow

1. **Fetch Data**: Retrieve all stored analyses from Firebase
2. **Process Statistics**: Calculate sentiment, category, and location summaries
3. **Generate Report**: Create comprehensive report with insights
4. **Return Data**: Send structured report response

## Environment Variables

Required environment variables:

```bash
# Gemini API
GEMINI_API_KEY=your_gemini_api_key

# Firebase Configuration
FIREBASE_PROJECT_ID=your_project_id
FIREBASE_PRIVATE_KEY_ID=your_private_key_id
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
FIREBASE_CLIENT_EMAIL=your_client_email
FIREBASE_CLIENT_ID=your_client_id
FIREBASE_AUTH_URI=https://accounts.google.com/o/oauth2/auth
FIREBASE_TOKEN_URI=https://oauth2.googleapis.com/token

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True
```

## Testing

### Using curl

**Health Check:**

```bash
curl http://localhost:8000/health
```

**Webhook Test:**

```bash
curl -X POST http://localhost:8000/webhook/elevenlabs \
  -H "Content-Type: application/json" \
  -d '{"event": "test", "text": "This is a test message"}'
```

**Report Generation:**

```bash
curl http://localhost:8000/report
```

### Using Python requests

```python
import requests

# Health check
response = requests.get("http://localhost:8000/health")
print(response.json())

# Webhook
webhook_data = {
    "event": "conversion_completed",
    "text": "This is a test message about audio quality",
    "user_id": "test_user"
}
response = requests.post(
    "http://localhost:8000/webhook/elevenlabs",
    json=webhook_data
)
print(response.json())

# Report
response = requests.get("http://localhost:8000/report")
print(response.json())
```

## Deployment

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp env.example .env
# Edit .env with your credentials

# Run server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Docker Deployment

```bash
# Build image
docker build -t elevenlabs-mcp-server .

# Run container
docker run -p 8000:8000 --env-file .env elevenlabs-mcp-server
```

### Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f
```

## Monitoring and Logging

The server includes comprehensive logging:

- Request/response logging
- Error tracking
- Performance metrics
- Service health monitoring

Logs are written to stdout and can be redirected to files or external logging services.

## Security Considerations

1. **Environment Variables**: Never commit `.env` files to version control
2. **API Keys**: Rotate API keys regularly
3. **Firebase Rules**: Configure Firestore security rules appropriately
4. **HTTPS**: Use HTTPS in production
5. **Rate Limiting**: Implement rate limiting for production use
6. **Input Validation**: Validate all incoming webhook data
7. **Error Handling**: Don't expose sensitive information in error messages
