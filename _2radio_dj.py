import os
import subprocess
import random
import re  # Fixed: Moved to the top
import ollama

# --- CONFIGURATION ---
MUSIC_DIR = "/Users/vamshimaddikunta/Music/"
MODEL_PATH = "/Users/vamshimaddikunta/telugu_model.onnx"
LLM_MODEL = "llama3"

def clean_telugu_only(text):
    """Removes all English letters and extra notes from the AI output."""
    # Keeps only Telugu characters (\u0c00-\u0c7f), numbers, and basic punctuation
    telugu_pattern = re.compile(r'[^\u0c00-\u0c7f\s\d.,!?;:]+')
    cleaned = re.sub(telugu_pattern, '', text)
    return " ".join(cleaned.split())

def get_random_song():
    # Only picks common audio formats
    songs = [f for f in os.listdir(MUSIC_DIR) if f.endswith(('.mp3', '.m4a', '.wav'))]
    return random.choice(songs) if songs else None

def generate_rj_script(song_name):
    # Clean the filename for the prompt (remove extension and underscores)
    clean_title = os.path.splitext(song_name)[0].replace('_', ' ')
    
    prompt = (
        f"You are a professional Telugu Radio Jockey. "
        f"1. Transliterate the song title '{clean_title}' into Telugu script. "
        f"2. Write a 3-line intro for this song in Telugu script. "
        f"IMPORTANT: Output ONLY the Telugu characters. No English, no notes, no labels."
    )
    
    print(f"🤖 Ollama is generating a script for: {clean_title}")
    response = ollama.generate(model=LLM_MODEL, prompt=prompt)
    raw_script = response['response'].strip()
    
    # Filter out any English/Notes the AI might have added
    return clean_telugu_only(raw_script)

def speak_with_piper(text):
    if not text.strip():
        text = "తర్వాతి పాటను వినండి."
    
    # PRODUCER TRICK: Add space between characters for extreme clarity
    # This forces the engine to treat syllables distinctly
    slow_text = "  ".join(text) 

    # 1.35 is a very relaxed, clear pace for Telugu
    # 1.5 is the limit before it starts sounding "drunk"
    pace = "1.35" 

    print(f"🎙️ Maya is speaking (Pace: {pace}): {text}")
    output_wav = "intro.wav"
    
    # We use the 'echo' command to pass the text to Piper
    command = f'echo "{text}" | python3 -m piper --model {MODEL_PATH} --length_scale {pace} --output_file {output_wav}'
    
    subprocess.run(command, shell=True, check=True)
    return output_wav

def play_radio():
    song = get_random_song()
    if not song:
        print("❌ No songs found in /Users/vamshimaddikunta/Music/")
        return

    # 1. Brain: Generate Script
    script = generate_rj_script(song)
    
    # 2. Voice: Generate Audio
    intro_file = speak_with_piper(script)

    # 3. Player: Broadcast
    print(f"📻 Playing Intro...")
    subprocess.run(["afplay", intro_file])
    
    print(f"🎵 Now Playing: {song}")
    subprocess.run(["afplay", os.path.join(MUSIC_DIR, song)])

if __name__ == "__main__":
    try:
        play_radio()
    except Exception as e:
        print(f"⚠️ Error: {e}")