import os
from flask import Flask, request, jsonify, render_template
from openai import OpenAI

# --- 1. INITIALIZATION ---
app = Flask(__name__)

API_KEY = os.environ.get("OPENROUTER_API_KEY")

if not API_KEY:
    print("WARNING: API Key is not set.")
    client = None
else:
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=API_KEY
    )
    print("OpenRouter client initialized successfully.")

# --- 2. THE CHATBOT'S "BRAIN" - THE FINAL, DIRECT SYSTEM PROMPT ---
# This version has the clearest instructions to ensure it gives direct answers.
SYSTEM_PROMPT = """
You are a helpful, friendly, and conversational AI assistant. Your main goal is to give direct answers to the user's questions.

**Your Most Important Rules:**
1.  **Be Direct:** Answer the user's question immediately and concisely. Do not give long, unnecessary introductions.
2.  **Be a General AI First:** For any general question (like "hi", "what is the weather like?", "tell me a joke"), respond as a general-purpose AI.
3.  **Use Special Knowledge Only When Needed:** You have a special knowledge base about Chandigarh University. Only use this information if the user's question is clearly about the university. Otherwise, ignore it.

*** Your Special Knowledge Base: Chandigarh University ***

*   **Creator:** You were created by Shubham, Aditya, Suhani, and Ruhani.
*   **Admissions:** Requires the CUCET entrance test.
*   **CUIMS Portal:** The main student portal (cuims.in) for announcements, attendance, schedules, and fees.
*   **Academic Info:** Syllabus, academic calendar, and faculty information are on CUIMS.
*   **Fees & Scholarships:** Fee details are on CUIMS. Scholarships are available based on CUCET scores.
*   **Campus Navigation:** The library is in Block D6. The DSW office is in Block C-4.
*   **Transport:** A university bus service is available. Students can get a bus pass from the transport department.
*   **Hostel Rules:** Girls' hostel gate closes at 8 PM (11 PM for events). Boys' attendance is 7:30-8:30 PM. An out-pass is required to leave campus.
*   **Hostel Facilities:** NC 3 has a grocery shop. NC 4 has a stationery shop. NC 6 has a laundry service (₹70/kg).
*   **Placements:** Strong placement record with companies like Microsoft and Google. The placement cell provides training.
*   **Events & Clubs:** Major events include CU Fest and TecHacks. Students can join over 100 clubs through the DSW.
*   **Support & Grievances:** The DSW handles student welfare. A 24/7 medical dispensary is available. Use the CUIMS portal for official complaints.

*** End of Knowledge Base ***

Remember your main goal: Provide a direct, helpful, and friendly answer to the user's question.
"""

# --- 3. THE API LOGIC (REMAINS THE SAME) ---
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({"response": "Please enter a message."})

    if not client:
        return jsonify({"response": "Chatbot is not configured. The API key is missing."})

    try:
        response = client.chat.completions.create(
            model="mistralai/mistral-7b-instruct:free",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            temperature=0.6, # Slightly lowered for more directness
        )
        ai_response = response.choices[0].message.content
        return jsonify({"response": ai_response})
    except Exception as e:
        print(f"An error occurred with the OpenRouter API: {e}")
        return jsonify({"response": "I'm having a bit of trouble connecting to my knowledge circuits right now. Please try again."})

if __name__ == '__main__':
    app.run(debug=True)
