# ------------------------------------------
# JARVIS - AI Assistant (Google-only)
# ------------------------------------------

# === Imports ===
import pyttsx3
import speech_recognition as sr
import datetime
import time
import webbrowser
import pyautogui
import sys
import os
import psutil
import json
import pickle
import random
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences
import requests
from bs4 import BeautifulSoup



# Disable TensorFlow OneDNN warnings
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

# === Load intents, model, tokenizer, label encoder ===
with open("intents.json") as file:
    data = json.load(file)

model = load_model("chat_model.h5")

with open("tokenizer.pkl", "rb") as handle:
    Tokenizer = pickle.load(handle)

with open("label_encoder.pkl", "rb") as encoder_file:
    label_encoder = pickle.load(encoder_file)

# -------------------- Voice Engine --------------------
def initialize_engine():
    engine = pyttsx3.init("sapi5")
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)
    engine.setProperty('rate', 160)
    engine.setProperty('volume', 1.0)
    return engine

def speak(text):
    engine = initialize_engine()
    print(f"JARVIS: {text}")
    engine.say(text)
    engine.runAndWait()

# -------------------- Listen --------------------
def command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=1)
        print("Listening...", end="", flush=True)
        audio = r.listen(source)

    try:
        query = r.recognize_google(audio, language='en-in')
        print(f"\rUser: {query}\n")
        return query.lower()
    except:
        print("\rCould not understand. Please repeat.")
        return "none"

# -------------------- Helpers --------------------
def cal_day():
    day = datetime.datetime.today().weekday() + 1
    day_dict = {1: 'Monday', 2: 'Tuesday', 3: 'Wednesday',
                4: 'Thursday', 5: 'Friday', 6: 'Saturday', 7: 'Sunday'}
    return day_dict.get(day, "Unknown")

def wishMe():
    hour = int(datetime.datetime.now().hour)
    t = time.strftime("%I:%M %p")
    day = cal_day()

    if 0 <= hour < 12:
        speak(f"Good Morning Sir, Today is {day} and the time is {t}")
    elif 12 <= hour < 16:
        speak(f"Good Afternoon Sir, Today is {day} and the time is {t}")
    else:
        speak(f"Good Evening Sir, Today is {day} and the time is {t}")

# -------------------- Open & Close --------------------
def open_social_media(command):
    sites = {
        "facebook": "https://www.facebook.com/",
        "whatsapp": "https://web.whatsapp.com/",
        "discord": "https://discord.com/",
        "instagram": "https://www.instagram.com/",
        "youtube": "https://www.youtube.com/"
    }
    for name, url in sites.items():
        if name in command:
            speak(f"Opening your {name}")
            webbrowser.open(url)
            return
    speak("Please tell me which site to open, boss.")

def close_social_media(command):
    social_sites = ["facebook", "whatsapp", "discord", "instagram", "youtube"]
    browsers = ["chrome.exe", "msedge.exe", "firefox.exe", "brave.exe"]

    for site in social_sites:
        if site in command:
            speak(f"Closing {site}, boss.")
            for browser in browsers:
                os.system(f"taskkill /f /im {browser} /t >nul 2>&1")
            return

    speak("Please tell me which social media to close, boss.")

def schedule():
    day = cal_day().lower()
    speak("Boss today's schedule is ")
    week = {
        "monday": "Boss,from 9 am to 1 pm you have AI and ML class,from 1 pm to 2 pm lunch break,from 2 pm to 4 pm you have AI and ML practical class",
        "tuesday": "Boss,from 9 am to 1 pm you have AI and ML class,from 1 pm to 2 pm lunch break,from 2 pm to 4 pm you have AI and ML practical class",
        "wednesday": "Boss,from 9 am to 1 pm you have AI and ML class,from 1 pm to 2 pm lunch break,from 2 pm to 4 pm you have AI and ML practical class",
        "thursday": "Boss,from 9 am to 1 pm you have AI and ML class,from 1 pm to 2 pm lunch break,from 2 pm to 4 pm you have AI and ML practical class",
        "friday": "Boss,from 9 am to 1 pm you have AI and ML class,from 1 pm to 2 pm lunch break,from 2 pm to 4 pm you have AI and ML practical class",
        "saturday": "Boss,today you have a half day",
        "sunday": "Boss,today is a holiday"
    }
    if day in week.keys():
        speak(week[day])
    else:
        speak("No classes scheduled for today.")

def openApp(command):
    apps = {
        "calculator": "C:/Windows/System32/calc.exe",
        "notepad": "C:/Windows/System32/notepad.exe",
        "command prompt": "C:/Windows/System32/cmd.exe",
        "paint": "C:/Users/varsh/AppData/Local/Microsoft/WindowsApps/mspaint.exe"
    }
    for name, path in apps.items():
        if f"open {name}" in command:
            speak(f"Opening {name}")
            os.startfile(path)
            return

def closeApp(command):
    apps = {
        "calculator": "Calculator.exe",
        "notepad": "Notepad.exe",
        "command prompt": "cmd.exe",
        "paint": "mspaint.exe"
    }
    for name, process in apps.items():
        if f"close {name}" in command:
            os.system(f"taskkill /f /im {process}")
            speak(f"Closing {name}")
            return

def browsing(query):
    if 'close' in query:
        speak("Closing browser, Boss...")
        os.system("taskkill /im chrome.exe /f")
        os.system("taskkill /im msedge.exe /f")
    else:
        speak("Boss, what should I search on Google?")
        s = command()
        webbrowser.open(f"https://www.google.com/search?q={s}")

def condition():
    usage = str(psutil.cpu_percent())
    speak(f"CPU is at {usage} percent")
    battery = psutil.sensors_battery()
    percentage = battery.percent
    speak(f"Our system has {percentage} percent battery.")

# -------------------- Google Search Fallback --------------------
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GOOGLE_CX = os.getenv("GOOGLE_CX")


def google_answer(query):
    try:
        api_key = os.getenv("GOOGLE_API_KEY")
        cx = os.getenv("GOOGLE_CX")

        if not api_key or not cx:
            print("❌ Missing Google API key or CX. Please set environment variables.")
            return "Google API key or CX missing."

        url = f"https://www.googleapis.com/customsearch/v1"
        params = {"key": api_key, "cx": cx, "q": query}

        response = requests.get(url, params=params)
        data = response.json()

        if "items" in data:
            answer = data["items"][0]["snippet"]
            print("✅ Google answer:", answer)
            speak(answer)
            return answer
        else:
            print("❌ No items found:", data)
            speak("Sorry boss, I couldn't find a clear answer on Google.")
            return None

    except Exception as e:
        print("❌ Google search error:", e)
        speak("Sorry boss, there was a problem connecting to Google.")
        return None

# -------------------- Main --------------------
if __name__ == "__main__":
    wishMe()

    while True:
        query = command()

        if "open google" in query or "open edge" in query:
            browsing(query)

        elif "close google" in query or "close edge" in query:
            browsing(query)

        elif any(f"close {x}" in query for x in ["facebook", "discord", "instagram", "whatsapp", "youtube"]):
            close_social_media(query)

        elif any(f"close {x}" in query for x in ["calculator", "notepad", "command prompt", "paint"]):
            closeApp(query)

        elif any(x in query for x in ["facebook", "discord", "instagram", "whatsapp", "youtube"]):
            open_social_media(query)

        elif any(f"open {x}" in query for x in ["calculator", "notepad", "command prompt", "paint"]):
            openApp(query)

        elif "clg time table" in query or "schedule" in query:
            schedule()

        elif "volume up" in query:
            pyautogui.press("volumeup")
            speak("Volume increased")

        elif "volume down" in query:
            pyautogui.press("volumedown")
            speak("Volume decreased")

        elif "volume mute" in query:
            pyautogui.press("volumemute")
            speak("Volume muted")

        elif "system condition" in query or "condition of system" in query:
            speak("Checking system condition")
            condition()

        elif "exit" in query or "quit" in query or "stop" in query:
            speak("Goodbye boss, shutting down.")
            sys.exit()

        else:
            print("No intent found — using Google search...")
            input_text = query
            padded_sequences = pad_sequences(
                Tokenizer.texts_to_sequences([input_text]), maxlen=20, truncating='post'
            )
            result = model.predict(padded_sequences)
            tag = label_encoder.inverse_transform([np.argmax(result)])

            found = False
            for i in data['intents']:
                if i['tag'] == tag:
                    speak(np.random.choice(i['responses']))
                    found = True
                    break

            if not found:
                google_answer(query)

