import os
import asyncio
import sounddevice as sd
from scipy.io.wavfile import write
from groq import Groq
from dotenv import load_dotenv
from loguru import logger

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Mic settings
SAMPLE_RATE = 44100
DURATION = 5  # Pehle testing ke liye 5 second record karega
TEMP_AUDIO_FILE = "temp_mic_input.wav"

async def listen() -> str:
    """
    Yeh function microphone se awaaz sunta hai, Groq ko bhejta hai, 
    aur text mein wapas return karta hai.
    """
    logger.info("Listening... (Speak now for 5 seconds)")
    print("🔴 RECORDING STARTED... (Boliye!)")
    
    try:
        # 1. Microphone se awaaz record karna
        recording = sd.rec(int(SAMPLE_RATE * DURATION), 
                           samplerate=SAMPLE_RATE, 
                           channels=1, 
                           dtype='int16')
        
        # Jab tak 5 second nahi ho jate, wait karo
        sd.wait() 
        
        # 2. Recording ko WAV file mein save karna
        write(TEMP_AUDIO_FILE, SAMPLE_RATE, recording)
        logger.success("Recording saved. Sending to AI brain...")
        print("🔴 RECORDING STOPPED. Processing...")
        
        # 3. Groq API ko audio file bhejna (Whisper AI)
        with open(TEMP_AUDIO_FILE, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                model="whisper-large-v3", 
                file=audio_file,
                response_format="text",
                language="ur" # <--- YEH LINE ADD KI HAI (Ab sirf Urdu samjhega)
            )
            
        logger.success(f"JARVIS heard: {transcription}")
        cleaned_text = transcription.strip()
        
        # FILTER: Agar bohot chota text hai (sirf dot ya noise), toh null return karo
        if len(cleaned_text) < 2:
            logger.warning("Audio too short or just noise. Ignoring.")
            return ""
            
        return cleaned_text
        
    except Exception as e:
        logger.error(f"Mic error: {e}")
        return ""
        
    finally:
        # 4. Clean up: Audio file delete kar do
        if os.path.exists(TEMP_AUDIO_FILE):
            os.remove(TEMP_AUDIO_FILE)

# --- TEST BLOCK ---
if __name__ == "__main__":
    # Test karne ke liye file directly run karein
    text = asyncio.run(listen())
    print(f"\n🎙️ You said: {text}")