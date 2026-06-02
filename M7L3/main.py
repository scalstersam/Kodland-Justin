import random
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import speech_recognition as sr
from googletrans import Translator
import time
import keyboard  # New dependency for Push-to-Talk

words_by_level = {
    "easy": ["kucing", "anjing", "apel", "susu", "matahari"],
    "medium": ["pisang", "sekolah", "teman", "jendela", "kuning"],
    "hard": ["teknologi", "universitas", "informasi", "pengucapan", "imajinasi"]
}

def record_push_to_talk(fs=16000):
    """Records audio only while the 'T' key is being held down."""
    print("\nPress and HOLD the [T] key to talk...")
    keyboard.wait('t')  # Wait until 'T' is pressed
    
    print("🔴 Recording... Start talking!")
    audio_data = []
    
    # Callback function to grab audio streams chunk by chunk
    def callback(indata, frames, time, status):
        audio_data.append(indata.copy())
        
    # Start an active recording stream
    with sd.InputStream(samplerate=fs, channels=1, dtype='int16', callback=callback):
        while keyboard.is_pressed('t'):
            time.sleep(0.05)  # Tiny sleep so it doesn't melt your CPU while holding 'T'
            
    print("🛑 Processing your voice...")
    
    # Concatenate all chunks into a single numpy array
    recording = np.concatenate(audio_data, axis=0)
    wav.write("input.wav", fs, recording)

def start_game():
    print("\n" + "—"*45)
    print("Untitled Spanish Learning Programme")
    print("—"*45)
    
    score = 0
    strikes = 0
    combo = 1
    
    # Pick your poison
    while True:
        level = input("Difficulty (easy/medium/hard)? Don't overthink it: ").lower().strip()
        if level in words_by_level:
            break
        print("Bro had one job (easy/medium/hard)")

    pool = words_by_level[level]
    random.shuffle(pool)

    for target in pool:
        if strikes >= 3:
            break
            
        print(f"\n🎯 Target word: {target.upper()}")
        print(f"Score: {score} | Strikes: {strikes}/3 | 🔥 Combo: x{combo}")
        
        # Swapped out the old automatic recording for the PTT function
        fs = 16000
        record_push_to_talk(fs)

        recog = sr.Recognizer()
        try:
            with sr.AudioFile("input.wav") as source:
                audio = recog.record(source)
            
            guess = recog.recognize_google(audio, language="id-ID").lower().strip()
            print(f"🗣️  You said: '{guess}'")
            
            if guess == target:
                points = 10 * combo
                score += points
                combo += 1
                print(f"✅ Nice. +{points} points.")
                
                trans = Translator()
                es_word = trans.translate(guess, dest='es').text
                print(f"🇪🇸 In Spanish, that's: '{es_word}'")
            else:
                strikes += 1
                combo = 1
                print(f"❌ Rip. You said '{guess}', but the word was '{target}'.")
                
        except sr.UnknownValueError:
            strikes += 1
            combo = 1
            print("💀 The mic heard nothing but dust. Strike added.")
        except Exception as e:
            print(f"🌐 Internet's dying. Fix it: {e}")

    print("\n" + "="*45)
    if strikes >= 3:
        print("GAME OVER. 📉")
        print("Mission failed. You'll get it next time.")
    else:
        print("VICTORY! 🏆")
        print("One step closer to being a Spanish master")
    
    print(f"Final Score: {score}")
    print("="*45)

if __name__ == "__main__":
    start_game()