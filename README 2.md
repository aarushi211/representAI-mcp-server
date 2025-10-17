# VoiceySurvey: Voice-Based Survey Platform
AI Interviewer is a voice-based AI agent designed to make data collection, dialogue facilitation, and civic engagement accessible to everyone through a simple phone call — no apps or internet required.

It enables organizations, civic agencies, developers, researchers, and community groups to collect structured and open-ended input from residents in multiple languages and accents, ensuring that community voices are heard early and often in planning processes.

With major upcoming infrastructure and construction projects, including the 2028 Los Angeles Summer Olympics, the AI Interviewer provides an inclusive, scalable, and cost-effective way for organizations to engage communities, gather actionable insights, and build trust.

## How it works
1. **Voice Interaction**
* Participants receive or make phone calls to the AI agent.
* The agent introduces itself and asks structured questions for surveys.
* Handles multiple languages and diverse accents, enabling broad community engagement.
* Inbound and Outbound calls - 
  * Inbound: Residents call at their convenience.
  * Outbound: AI proactively reaches residents.
  * Missed calls trigger voicemails or retries.
* We are using **ElevenLabs** to trigger calls using an AI agent.
2. **Transcription and Database**
* The call is converted to text using the Speech to Text models available on ElevenLabs
* The transcription is sent to **LLM**.
* Using LLM, we structure the transcription to extract relevant information.
* The structured information is sent to Firebase, which is a NoSQL database for storage.
* Firebase is connected to our lovable website.
3. **Report and Visualisation**
* Using Lovable, we created a landing page.
* The landing page consists of various visualisations such as heatmaps, histograms, pie charts, etc, using the information stored in Firebase.
* These visualisations are updated in real time after each call.
* Through these visualisations, the related people can make informed decisions.

![WhatsApp Image 2025-10-17 at 03 50 02_0b470363](https://github.com/user-attachments/assets/73615a86-bdee-4636-abaa-0c65311b507d)


## Advantages over Traditional Surveys
* **Accessible & Inclusive:** Works with any phone, supports multiple languages, and reaches underrepresented communities.
* **Higher Engagement:** Interactive voice calls encourage participation and allow proactive outreach.
* **Richer Data:** Captures open-ended responses and sentiment; AI structures it automatically.
* **Real-Time Insights:** Transcriptions are processed and visualised instantly on the dashboard.
* **Scalable & Cost-Effective:** AI handles thousands of calls without human intervention.
* **Builds Trust:** Community members feel heard, promoting inclusive and data-driven decision-making.

## Strategic Vision
The long-term goal is to build an AI-powered civic engagement infrastructure that amplifies underrepresented voices and helps decision-makers listen at scale.

By leveraging voice-based AI, the AI Interviewer ensures that community feedback guides development rather than reacting to it, promoting inclusive, data-driven civic planning.

## Venture Potential
* **Government & Civic Agencies:** Can be deployed city-wide for community feedback, infrastructure planning, public health surveys, and disaster preparedness.
* **Private Sector & Research:** Companies and research institutions can use it for market research, social studies, and community sentiment analysis.
* **Cost-Effective & Scalable:** Automated AI calls reduce the need for human interviewers, lowering operational costs while enabling large-scale outreach.
* **Data as a Service:** Structured, real-time insights can be packaged for dashboards, reports, or predictive analytics, creating monetization opportunities.
* **Social Impact:** Amplifies underrepresented voices, promotes equitable participation, and fosters trust between communities and decision-makers.
* **Strategic Relevance:** Perfectly positioned for large events and initiatives (e.g., the 2028 Los Angeles Olympics) to capture broad community sentiment efficiently and inclusively.

## Team
1. Adnan Jaber
2. Aarushi Jain
3. Atharva Japappa
4. Gautham Anand
5. Manas Dalvi
