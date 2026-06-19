from google import genai
import pyttsx3
import speech_recognition as sr
import sounddevice as sd
import numpy as np
from datetime import datetime
import os
import sys
import webbrowser
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()

# Gemini API Setup
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("ERROR: GEMINI_API_KEY not found. Make sure your .env file is "
          "in the same folder as this program and contains:")
    print('GEMINI_API_KEY=your_key_here')
    input("Press Enter to exit...")
    sys.exit(1)

client = genai.Client(api_key=api_key)

# Speech Recognition Setup
recognizer = sr.Recognizer()


def speak(text):
    # Re-initializing the engine each call avoids pyttsx3's well-known
    # issue where runAndWait() silently breaks after the first call
    # inside a loop.
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()
    engine.stop()


def listen(duration=5, sample_rate=16000):
    print(f"\nListening for {duration} seconds. Speak now...")

    recording = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="int16"
    )
    sd.wait()  # waits until recording is finished

    print("Processing audio...")

    # Package the raw recording into a format speech_recognition understands
    audio_bytes = recording.tobytes()
    audio = sr.AudioData(audio_bytes, sample_rate, 2)  # 2 = bytes per int16 sample

    try:
        text = recognizer.recognize_google(audio)
        print("You:", text)
        return text

    except sr.UnknownValueError:
        print("Google could not understand the audio.")
        return ""

    except sr.RequestError as e:
        print("Google Speech API error:", e)
        return ""


def save_chat(user, reply):
    with open("chat_log.txt", "a", encoding="utf-8") as file:
        file.write(f"\n[{datetime.now()}]\n")
        file.write(f"You: {user}\n")
        file.write(f"Jarvis: {reply}\n")


# System Commands
def handle_command(user):
    command = user.lower()

    if "open chrome" in command:
        # webbrowser is more portable than os.startfile("chrome.exe"),
        # which only works if chrome.exe happens to be on PATH.
        webbrowser.open("https://www.google.com")
        return "Opening Chrome."

    elif "open vscode" in command or "open visual studio code" in command:
        os.system("code")
        return "Opening Visual Studio Code."

    elif "time" in command:
        return datetime.now().strftime("The time is %I:%M %p")

    elif "date" in command:
        return datetime.now().strftime("Today is %d %B %Y")

    elif command.startswith("search"):
        query = command.replace("search", "").strip()

        if query:
            webbrowser.open(
                "https://www.google.com/search?q=" + quote_plus(query)
            )
            return "Searching Google."

    return None


print("Jarvis is ready!")
print("Type your message normally.")
print("Type 'voice' to speak.")
print("Type 'exit' to quit.")


while True:

    choice = input("\nYou: ")

    if choice.lower() == "exit":
        print("Jarvis: Goodbye!")
        speak("Goodbye!")
        break

    if choice.lower() == "voice":
        user = listen()

        if not user:
            continue

    else:
        user = choice

    try:

        # Check commands first
        command_reply = handle_command(user)

        if command_reply:
            reply = command_reply

        else:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=user
            )

            reply = response.text.strip() if response.text else ""

        print("\nJarvis:", reply)

        if reply:
            speak(reply)

        save_chat(user, reply)

    except Exception as e:
        print("\nJarvis: Sorry, I encountered an error.")
        print("Technical Error:", e)