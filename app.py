import streamlit as st
import os
import io
import streamlit.components.v1 as components
from google import genai
from dotenv import load_dotenv
from streamlit_mic_recorder import mic_recorder
import speech_recognition as sr
from pydub import AudioSegment

# 1. Configuration
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
st.set_page_config(page_title="Jarvis Web", page_icon="🤖")

# 2. Browser Speech Function (Uses Edge/Chrome internal engine)
def speak_in_browser(text):
    clean_text = text.replace('"', '\\"').replace('\n', ' ')
    js_code = f"""
    <script>
        var msg = new SpeechSynthesisUtterance("{clean_text}");
        window.speechSynthesis.speak(msg);
    </script>
    """
    components.html(js_code, height=0)

st.title("Jarvis Chatbot 🤖")

# Initialize Chat Memory
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 3. Handle Voice Input
audio = mic_recorder(start_prompt="🎤 Speak", stop_prompt="Stop")
user_input = None

if audio:
    st.write("Processing voice...")
    try:
        # Convert web-audio to WAV using pydub
        audio_file = io.BytesIO(audio['bytes'])
        sound = AudioSegment.from_file(audio_file)
        wav_io = io.BytesIO()
        sound.export(wav_io, format="wav")
        wav_io.seek(0)
        
        # Transcribe
        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_io) as source:
            audio_data = recognizer.record(source)
            user_input = recognizer.recognize_google(audio_data)
            st.write(f"You said: {user_input}")
    except Exception as e:
        st.error(f"Error processing audio: {e}")
else:
    # Allow typed input as fallback
    user_input = st.chat_input("Say something...")

# 4. Generate Response
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_input
        )
        reply = response.text
        st.markdown(reply)
        speak_in_browser(reply) 
    
    st.session_state.messages.append({"role": "assistant", "content": reply})