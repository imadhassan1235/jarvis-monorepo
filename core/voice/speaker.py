import asyncio
import os
import edge_tts
from loguru import logger

# Voice: Urdu ki natural female voice
VOICE = "ur-PK-UzmaNeural"

async def speak(text: str):
    if not text.strip():
        return

    logger.info(f"JARVIS is speaking: {text}")
    output_file = "temp_speech.mp3"
    
    # Safety: Purani file delete karo
    if os.path.exists(output_file):
        os.remove(output_file)
        
    try:
        # 1. Text ko MP3 mein convert karna
        communicate = edge_tts.Communicate(text, VOICE)
        await communicate.save(output_file)
        
        if not os.path.exists(output_file) or os.path.getsize(output_file) == 0:
            raise Exception("TTS failed.")
            
        logger.success("Audio generated. Playing hidden...")
        
        # 2. Awaz ke lambe ka andaza lagana
        wait_time = max(2, (len(text) / 10) + 1.5)
        
        # 3. Windows .NET MediaPlayer (100% Hidden, Sirf Awaz, Koi UI nahi)
        ps_script = f"""
        Add-Type -AssemblyName presentationCore
        $player = New-Object System.Windows.Media.MediaPlayer
        $player.Open('{os.path.abspath(output_file)}')
        $player.Play()
        Start-Sleep -Seconds {wait_time}
        """
        
        process = await asyncio.create_subprocess_exec(
            "powershell", "-NoProfile", "-Command", ps_script,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL
        )
        
        # 4. CRASH FIX: Agar PowerShell hang ho jaye toh automatically force break
        try:
            await asyncio.wait_for(process.wait(), timeout=wait_time + 2)
        except asyncio.TimeoutError:
            process.kill()
            logger.warning("Audio timeout, moving on...")
            
    except Exception as e:
        logger.error(f"Error in speech: {e}")
        print(f"\n[JARVIS Voice Error] Fallback Text: {text}\n")
        
    finally:
        # 5. End mein file delete
        if os.path.exists(output_file):
            try:
                os.remove(output_file)
            except:
                pass