import streamlit as st
import speech_recognition as sr
from geopy.geocoders import Nominatim
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from playsound import playsound
import threading

# -----------------------------
# CONFIGURATION
# -----------------------------

EMERGENCY_WORDS = ["help me", "don't touch me", "emergency", "call for help"]

EMERGENCY_EMAILS = {
    "Father": "akshayaneeradi09@gmail.com",
    "Brother": "rangapuramsaakshithagoud@gmail.com"
}

SENDER_EMAIL = "sharanyasrimudapelli@gmail.com"
APP_PASSWORD = "arlk jpob jmjk gksm"  # App password (not regular password)

# Global thread-safe flag
is_listening = False

# -----------------------------
# EMAIL FUNCTION
# -----------------------------

def send_emergency_email(command, location_text, time_now):
    for name, email in EMERGENCY_EMAILS.items():
        try:
            msg = MIMEMultipart()
            msg["From"] = SENDER_EMAIL
            msg["To"] = email
            msg["Subject"] = "🚨 EMERGENCY ALERT"

            body = f"""
            Emergency command detected: {command.upper()}
            Location: {location_text}
            Time: {time_now}

            Please check immediately.
            """
            msg.attach(MIMEText(body, "plain"))

            server = smtplib.SMTP("smtp.gmail.com", 587)
            server.starttls()
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.sendmail(SENDER_EMAIL, email, msg.as_string())
            server.quit()

            print(f"📧 Email sent to {name} ({email})")
        except Exception as e:
            print(f"Failed to send email to {name}: {e}")

# -----------------------------
# EMERGENCY RESPONSE
# -----------------------------

def handle_emergency(command):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    geolocator = Nominatim(user_agent="emergency_app")
    location = geolocator.geocode("Hyderabad")  # Simulate location
    location_text = location.address if location else "Unknown Location"

    # Send email and play alarm sound in separate threads
    threading.Thread(target=send_emergency_email, args=(command, location_text, now)).start()
    threading.Thread(target=playsound, args=("fire_alarm.mp3",)).start()

# -----------------------------
# LISTENING FUNCTION
# -----------------------------

def listen_loop():
    global is_listening
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    with mic as source:
        recognizer.adjust_for_ambient_noise(source)
        print("🎤 Listening... Speak now")

        while is_listening:
            try:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
                command = recognizer.recognize_google(audio).lower()
                print(f"🗣️ You said: {command}")

                if any(word in command for word in EMERGENCY_WORDS):
                    is_listening = False
                    print(f"🚨 Emergency detected: '{command}'")
                    handle_emergency(command)
                    break

            except sr.WaitTimeoutError:
                continue
            except sr.UnknownValueError:
                continue
            except Exception as e:
                print(f"Listening Error: {e}")
                break

# -----------------------------
# STREAMLIT UI
# -----------------------------

st.set_page_config(page_title="Voice Emergency Alert", layout="centered")
st.title("🔊 Voice Emergency Activation System")

# UI-controlled flag
if "listening" not in st.session_state:
    st.session_state["listening"] = False

col1, col2 = st.columns(2)

with col1:
    if st.button("▶️ Start Listening"):
        st.session_state.listening = True
        is_listening = True
        threading.Thread(target=listen_loop).start()
        st.warning("🎤 Speak now...")

with col2:
    if st.button("⏹️ Stop Listening"):
        st.session_state.listening = False
        is_listening = False
        st.warning("🛑 Listening stopped.")

st.markdown("Speak clearly and say emergency keywords like **'help me'**, **'don't touch me'**, etc.")
