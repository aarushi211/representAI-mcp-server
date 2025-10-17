from mcp.server.fastmcp import FastMCP
import json
from google import genai
import re

client = genai.Client(api_key="AIzaSyCC2a4t8GE6LTr_ZTPDTKE5P-n6-OQBakM")

server = FastMCP(
    name="Fetch Context",
    host="0.0.0.0",
    port=8050
)


@server.tool()
async def data_extractor(transcript: str) -> dict | None:
    """
    Tool to extract strructured JSON of data from a call transcript between a survey agent and a respondent.

    :param transcript: The verbatim transcript of the phone call.
    :return: A dictionary containing the extracted data points from the transcript.
    """

    prompt = f"""
                You are an expert data extraction agent trained to extract structured information from phone call transcripts between a survey agent and a respondent.
                
                You will be provided with a verbatim transcript of a phone call. The transcript consists of alternating turns between the survey agent (interviewer) and the respondent (user). The agent asks survey questions, and the user provides answers.
                
                Your task is to extract specific data points from the conversation and return them in a valid JSON object, following the schema and rules below.
                
                ### Extraction Schema
                
                Extract and return the following fields:
                
                *   *Name*: The full name of the respondent, if mentioned.
                *   *Location*: The respondent’s stated city, neighborhood, or area.
                *   *How many times metro taken*: The number of times the respondent reports taking the metro (include explicit counts such as “twice a week,” or estimates like “rarely” → "rarely").
                *   *Problems when taking metro*: Any problems, complaints, or issues the respondent mentions while taking the metro (summarize concisely if multiple).
                
                ### Output Format
                
                Your response must strictly follow this format:
                
                json
                {
                  "Name": "",
                  "Location": "",
                  "How many times metro taken": "",
                  "Problems when taking metro": ""
                }
                
                
                If any information is not mentioned or unclear, fill the field with null (not an empty string).
                
                ### Guardrails
                
                *   Do not infer information that is not explicitly or implicitly stated in the transcript.
                *   Do not include dialogue, commentary, or explanation in your output—only the JSON object.
                *   Maintain factual accuracy and neutrality.
                *   Normalize text (e.g., convert “two times” → 2, “once a week” → "once a week").
                *   If the respondent lists multiple problems, summarize them in a concise comma-separated string.
    """

    # Send request to the model with MCP function declarations
    response = await client.aio.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=prompt,
        config=genai.types.GenerateContentConfig(
            temperature=0.0,
        ),
    )

    # Remove any leading or trailing whitespace from the response text
    if not response or not response.candidates:
        return {"error": "No response from model"}

    try:
        # Obtain the raw text from the candidate response
        json_text = response.candidates[0].content.parts[0].text
        # Remove markdown code fences if present
        json_text = re.sub(r"^```(?:json)?\s*", "", json_text, flags=re.MULTILINE)
        json_text = re.sub(r"\s*```$", "", json_text, flags=re.MULTILINE)
        # Parse the cleaned JSON text
        data = json.loads(json_text)

        return data
    except json.JSONDecodeError:
        return {"error": "Invalid JSON response from model"}


# Run the server
if __name__ == "__main__":
    try:
        server.run(transport="sse")
    except KeyboardInterrupt:
        print("Server stopped by user.")