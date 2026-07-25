import os
from dotenv import load_dotenv
from groq import Groq

# 1. Check kar rahe hain ke .env file load ho rahi hai ya nahi
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

print(f"--- DEBUG INFO ---")
print(f"Key found: {api_key is not None}")
if api_key:
    print(f"Key length: {len(api_key)} (Should be around 50+ chars)")
    print(f"First 10 letters: {api_key[:10]}...")
else:
    print("ERROR: API Key is EMPTY! .env file check karo.")

# 2. Agar key mili, toh AI ko call karte hain
if api_key:
    try:
        print("\n--- CONNECTING TO GROQ ---")
        client = Groq(api_key=api_key)
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": "Say hello in one word."}],
            max_tokens=5
        )
        
        print("SUCCESS! AI replied:")
        print(response.choices[0].message.content)
        
    except Exception as e:
        print("FAILED! Error details:")
        print(type(e).__name__, "-", e)