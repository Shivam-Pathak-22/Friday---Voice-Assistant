from tkinter import Tk, Canvas, Text, Button, PhotoImage, Scrollbar, INSERT, END, Y
from pathlib import Path
import threading
import pyttsx3
import datetime
import wikipedia
import webbrowser
import random
import speech_recognition as sr
import smtplib
import ssl
import song
import requests
import json
import re
import pywhatkit
from bs4 import BeautifulSoup
import os
import psutil
import pyautogui
from openai import OpenAI
import google.generativeai as genai
import time
import hashlib
import pvporcupine
import pyaudio
import struct
from dotenv import load_dotenv

load_dotenv()  # Load variables from .env

# Access environment variables
openai_api_key = os.getenv("OPENAI_API_KEY")
porcupine_key = os.getenv("PORCUPINE_ACCESS_KEY")
weather_key = os.getenv("WEATHER_API_KEY")
dish_key = os.getenv("DISH_API_KEY")
gemini_key = os.getenv("GEMINI_API_KEY")
email = os.getenv("EMAIL_ADDRESS")
email_password = os.getenv("EMAIL_PASSWORD")
auth_password = os.getenv("AUTH_PASSWORD")

client = OpenAI(api_key= openai_api_key) 

# Get the path of the current file
current_file_path = os.path.abspath(__file__)

# Get the parent directory of the current file
parent_directory = os.path.dirname(current_file_path)

# Set the path to the assets directory relative to the parent directory
assets_directory_path = os.path.join(parent_directory, "assets", "frame0")

# Use the relative file path in your code
ASSETS_PATH = Path(assets_directory_path)

def relative_to_assets(path: str) -> Path:
    return ASSETS_PATH / Path(path)


# Set up text-to-speech engine
engine = pyttsx3.init('sapi5')
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)

#Patterns & Responses for chating with friday
patterns = [
    ["hi", "hello", "hey", "hi there"],
    ["how are you", "how are things", "how's it going", "how do you do"],
    ["what is your name", "what's your name", "can i know your name", "who are you"],
    ["how old are you", "what is your age"],
    ["what do you do", "what is your job", "what do you do for a living", "what are you doing", "what's up"],
    ["tell me a joke", "say something funny"],
    ["bye", "goodbye", "see you later", "have a nice day"]
]

responses = [
    ["Hello!", "Hi there!", "Hey!"],
    ["I'm doing great, thanks for asking!", "All good here!", "Just doing assistant things!"],
    ["I'm FRIDAY, your personal AI assistant.", "I'm Friday. Your go-to AI helper.", "You can call me FRIDAY."],
    ["I don’t really age, but I’m always up to date!", "Time doesn’t apply to me, but thanks for asking!"],
    ["Just hanging out, helping you!", "I'm always on standby to help!", "Doing what I do best—assisting you!"],
    ["Why don't skeletons fight each other? They don't have the guts!", "I'm reading a book on anti-gravity. It's impossible to put down!"],
    ["Goodbye!", "See you soon!", "Catch you later!"]
]

# Define function to speak text
def speak(text, text_widget):
    print(f":{text}")  # added for test
    text_widget.configure(state="normal")
    text_widget.insert("end", f"FRIDAY: {text}\n")
    text_widget.see(END)
    text_widget.configure(state="disabled")
    engine.say(text) # speak the audio
    engine.runAndWait() # wait for speech to complete

# Define function to recognize speech
def takeCommand():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Calibrating for ambient noise...")
        r.adjust_for_ambient_noise(source, duration=1)  # reduce sensitivity to noise

        print("Listening...")
        text_widget.configure(state="normal")
        text_widget.insert("end", f"FRIDAY: Listening...\n")
        text_widget.see(END)
        text_widget.configure(state="disabled")

        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=7)
        except sr.WaitTimeoutError:
            print("Listening timed out while waiting for phrase to start")
            text_widget.configure(state="normal")
            text_widget.insert("end", f"FRIDAY: Didn't catch anything. Try again.\n")
            text_widget.see(END)
            text_widget.configure(state="disabled")
            return "None"

    try:
        print("Recognizing...")
        text_widget.configure(state="normal")
        text_widget.insert("end", f"FRIDAY: Recognizing...\n")
        text_widget.see(END)
        text_widget.configure(state="disabled")

        query = r.recognize_google(audio, language='en-in')
        text_widget.configure(state="normal")
        text_widget.insert("end", f"YOU: {query}\n")
        text_widget.see(END)
        text_widget.configure(state="disabled")
        print(f"You said: {query}")

    except sr.UnknownValueError:
        text_widget.configure(state="normal")
        text_widget.see(END)
        text_widget.configure(state="disabled")
        return "None"

    except sr.RequestError as e:
        text_widget.configure(state="normal")
        text_widget.insert("end", f"FRIDAY: Could not request results; {e}\n")
        text_widget.see(END)
        text_widget.configure(state="disabled")
        return "None"

    return query.lower()

#for logging the unhandled queries for making it better 
def log_unhandled_query(query):
    with open('unhandled_queries.txt', 'a') as f:
        f.write(query+'\n')

# for logging and maintaing a History
def log_query(query):
    with open("query_history.txt", "a") as f:
        f.write(f"{datetime.datetime.now()}: {query}\n")

window = Tk()

window.geometry("800x500")
window.configure(bg="#FFFFFF")
window.title("F.R.I.D.A.Y")

canvas = Canvas(
    window,
    bg="#FFFFFF",
    height=500,
    width=800,
    bd=0,
    highlightthickness=0,
    relief="ridge"
)
canvas.place(x=0, y=0)

image_image_1 = PhotoImage(file=relative_to_assets("image_1.png"))
image_1 = canvas.create_image(
    400.0,
    250.0,
    image=image_image_1
)

image_image_2 = PhotoImage(file=relative_to_assets("image_2.png"))
image_2 = canvas.create_image(
    399.0,
    211.0,
    image=image_image_2
)

# Text widget with scrollbar
text_widget = Text(
    window,
    wrap="word",
    font=("Helvetica", 12),
    bg="#D9D9D9",
    relief="flat",
    state='disabled'
)
text_widget.place(x=50, y=366.5, width=699, height=114)

scrollbar = Scrollbar(window)
scrollbar.place(x=749, y=366.5, height=114)

text_widget.config(yscrollcommand=scrollbar.set)
scrollbar.config(command=text_widget.yview)

####################################################################################################
#Features
####################################################################################################

# Function to wake friday
def listen_for_wake_word():
    porcupine = pvporcupine.create(access_key=porcupine_key , keyword_paths=["hey-friday_en_windows_v3_0_0.ppn"])
    pa = pyaudio.PyAudio()
    stream = pa.open(
        rate=porcupine.sample_rate,
        channels=1,
        format=pyaudio.paInt16,
        input=True,
        frames_per_buffer=porcupine.frame_length
    )
    while True:
        pcm = stream.read(porcupine.frame_length, exception_on_overflow=False)
        pcm = struct.unpack_from("h" * porcupine.frame_length, pcm)
        result = porcupine.process(pcm)
        if result >= 0:
            print("Wake word detected!")
            run_friday()

# Function to play a song
def play_song():
    # Ask the user for the name of the song to play
    speak("Sure, what song would you like to play?", text_widget)
    song_name = takeCommand().lower()

    # Check if the user provided a song name
    if song_name:
        # Call the play_song() function from the song.py file
        try:
            song.search_and_play_song(song_name)
        except:
            speak("Sorry, there was an error playing that song.", text_widget)
    else:
        speak("Sorry, I didn't catch the name of the song.", text_widget)

#Fuction For Weather
def get_weather(city):
    # API key and base URL
    api_key = weather_key 
    base_url = f"http://api.openweathermap.org/data/2.5/weather?appid={api_key}&q="
    
    # format the city name
    city = re.sub('[^A-Za-z]+', '', city)
    
    # make the API call
    try:
        url = base_url + city
        response = requests.get(url)
        data = json.loads(response.text)
    except:
        return "Sorry, I could not get the weather for that city."
    
    # parse the API response
    if data["cod"] == "404":
        return "Sorry, I could not find the weather for that city."
    else:
        weather_description = data["weather"][0]["description"]
        temperature = round(data["main"]["temp"] - 273.15, 1)
        feels_like = round(data["main"]["feels_like"] - 273.15, 1)
        humidity = data["main"]["humidity"]
        wind_speed = data["wind"]["speed"]
        
        # construct the response
        response = f"The weather in {city} is {weather_description}, with a temperature of {temperature} degrees Celsius. It feels like {feels_like} degrees Celsius, with a humidity of {humidity}% and a wind speed of {wind_speed} meters per second."
        return response

def run_get_weather():
    speak("Sure, which city would you like the weather for?", text_widget)
    city = takeCommand().lower()
    weather = get_weather(city)
    speak(weather, text_widget) 

# Getting Recipies Via Spooncacular API 
def how_to_make(dish_name):
    api_key = dish_key 
    url = f'https://api.spoonacular.com/recipes/complexSearch?apiKey={api_key}&query={dish_name}&number=1'
    response = requests.get(url)
    data = response.json()

    if data['totalResults'] == 0:
        speak("Sorry, I couldn't find instructions for that dish.", text_widget)
        return
    else:
        recipe_id = data['results'][0]['id']
        url = f'https://api.spoonacular.com/recipes/{recipe_id}/analyzedInstructions?apiKey={api_key}'
        response = requests.get(url)
        data = response.json()

        if not data:
            speak("Sorry, I couldn't find instructions for that dish.", text_widget)
            return
        else:
            instructions = data[0]['steps']
            for i, step in enumerate(instructions[:3]):
                speak(f"Step {i+1}:{step['step']}", text_widget)
            return

#Youtube Search
def YouTubeSearch(term):
    query = term.lower().replace("friday", "").replace("search youTube for", "").replace("on youtube", "").replace("youtube search","")

    # Get the path of the current file
    current_file_path = os.path.abspath(__file__)

    # Get the parent directory of the current file
    parent_directory = os.path.dirname(current_file_path)

    # Set the relative path to the data file
    data_file_path = os.path.join(parent_directory, "Data.txt")

    # Open the data file using the relative file path
    with open(data_file_path, "a") as file:
        file.write(query + "\n")


    url = "https://www.youtube.com/results?search_query=" + query
    webbrowser.open(url)

    speak("This is what I found for your search.", text_widget)
    pywhatkit.playonyt(query)
    speak("This may also help you, sir.", text_widget)

#Whatsapp Automations

# Define the contacts
contacts = {
    "mum": os.getenv("CONTACT_MUM"),
    "dad": os.getenv("CONTACT_DAD"),
    "akshay": os.getenv("CONTACT_AKSHAY"),
    "anikesh": os.getenv("CONTACT_ANIKESH")
}

# Define the function to send messages
def send_whatsapp_message():
    # Ask for the contact name and message to send
    speak("Who do you want to send a message to?", text_widget)
    contact_name = takeCommand().lower()
    
    speak("What message do you want to send?", text_widget) 
    message = takeCommand().lower()

    # Confirm the message
    speak(f"You want to send the following message to {contact_name}:", text_widget)
    speak(message, text_widget)
    speak("Are you sure you want to send this message?", text_widget)
    confirmation = takeCommand().lower()

    # Send the message if confirmed
    if confirmation.lower() == "yes" or confirmation.lower() == "yeah":
        phone_number = contacts.get(contact_name)
        if phone_number:
            pywhatkit.sendwhatmsg_instantly(phone_number, message)
            speak(f"Message sent to {contact_name}", text_widget)
        else:
            speak(f"Sorry, I couldn't find the contact {contact_name}", text_widget)
    else:
        speak("Message not sent", text_widget)

# Window automation: shut down
def shut_down():
    """
    Prompts the user for confirmation before shutting down the system.
    """
    message = "Are you sure you want to shut down your system?"
    speak(message, text_widget)
    
    confirmation = takeCommand()
    if confirmation.lower() in ["yes", "yeah"]:
        os.system("shutdown /s /t 5")
    else:
        funny_messages = [
            "Ok sir, let's keep working. Did you know that the shortest war in history lasted only 38 minutes?",
            "Alright, let's keep going. Did you know that laughter is contagious and can improve your immune system?",
            "No problem, let's continue. Did you know that the first computer mouse was made of wood?",
            "Sure thing, let's get back to work. Did you know that the world's largest snowflake on record measured 15 inches wide and 8 inches thick?",
            "Got it, let's keep going. Did you know that a group of flamingos is called a flamboyance?"
        ]
        funny_message = random.choice(funny_messages)
        speak(funny_message, text_widget)

# Window automation: restart
def restart():
    """
    Prompts the user for confirmation before restarting the system.
    """
    message = "Are you sure you want to restart your system?"
    speak(message, text_widget)
    
    confirmation = takeCommand()
    if confirmation.lower() in ["yes", "yeah"]:
        funny_messages = [
            "Alright, see you on the other side. Did you know that the first computer virus was created in 1983?",
            "Got it, restarting now. Did you know that the first webcam was created to monitor a coffee pot at the University of Cambridge?",
            "Ok sir, meet you on the flip side. Did you know that the first smartphone was invented in 1992 by IBM?",
            "No problem, restarting now. Did you know that the first computer programmer was a woman named Ada Lovelace?",
            "Sure thing, see you soon. Did you know that the first domain name ever registered was symbolics.com in 1985?"
        ]
        funny_message = random.choice(funny_messages)
        speak(funny_message, text_widget)
        os.system("shutdown /r /t 5")
    else:
        funny_messages = [
            "No worries, let's keep working. Did you know that a group of penguins in the water is called a raft?",
            "Alright, back to work. Did you know that the world's oldest piece of chewing gum is over 9,000 years old?",
            "Got it, let's continue. Did you know that a group of hedgehogs is called a prickle?",
            "Sure thing, let's keep going. Did you know that the longest wedding veil on record was over 20 feet long?",
            "Ok sir, let's keep working. Did you know that the world's largest snow maze is over 91,000 square feet?"
        ]
        funny_message = random.choice(funny_messages)
        speak(funny_message, text_widget)

# Window automation: Open basic applications
# NotePad
def open_notepad():
    """
    Opens Notepad application.
    """
    speak("Opening Notepad.", text_widget)
    os.system("start notepad.exe")
#Word
def open_word():
    """
    Opens Microsoft Word application.
    """
    speak("Opening Word.", text_widget)
    os.system("start winword.exe")
#Excel
def open_excel():
    """
    Opens Microsoft Excel application.
    """
    speak("Opening Excel.", text_widget)
    os.system("start excel.exe")
#PowerPoint
def open_powerpoint():
    """
    Opens Microsoft PowerPoint application.
    """
    speak("Opening PowerPoint.", text_widget)
    os.system("start powerpnt.exe")

#Paint
def open_paint():
    """
    Opens Microsoft Paint application.
    """
    speak("Opening Paint.", text_widget)
    os.system("start mspaint.exe")
#Calculator
def open_calc():
    """
    Opens Calculator application.
    """
    speak("Opening Calculator.", text_widget)
    os.system("start calc.exe")
#Cmd
def open_cmd():
    """
    Opens Command Prompt application.
    """
    speak("Opening Command Prompt.", text_widget)
    os.system("start cmd.exe")
#Photos
def open_photos():
    """
    Opens Photos application.
    """
    speak("Opening Photos.", text_widget)
    os.system("start ms-photos://")
#Camera
def open_camera():
    """
    Opens Camera application.
    """
    speak("Opening Camera.", text_widget)
    os.system(r'start explorer shell:appsfolder\Microsoft.WindowsCamera_8wekyb3d8bbwe!App')

#spotify
def open_spotify():
    """
    Opens Spotify application.
    """
    speak("Opening Spotify.", text_widget)
    os.system("start spotify.exe")


#JokeApi
def ai_joke():
    """
    Tells a joke about AI ruling the world using JokeAPI.
    """
    # Make API request
    url = "https://v2.jokeapi.dev/joke/Any"
    params = {
        "type": "twopart",
        "blacklistFlags": "religious,political,racist,sexist,explicit"
    }
    response = requests.get(url, params=params)
    
    # Parse API response
    data = response.json()
    setup = data['setup']
    punchline = data['delivery']
    
    speak(f"Here's a joke for you, sir. {setup} {punchline}.", text_widget)
    engine.runAndWait()

#Windows Automation: Check Battery Level
def check_battery():
    battery = psutil.sensors_battery()
    plugged = battery.power_plugged
    percent = battery.percent
    if plugged:
        message = "Your battery is currently charging, and the battery level is at " + str(percent) + "%."
    else:
        message = "Your battery is currently not charging, and the battery level is at " + str(percent) + "%."

    # Random funny comment
    funny_comments = ["Don't forget to feed your battery with electricity!",
                      "I hope your battery isn't running on fumes.",
                      "Your battery level is enough don't take much tension!",
                      "Your battery is doing great, keep it up!"]
    message += " " + random.choice(funny_comments)
    speak(message, text_widget)



#Windows Automation: Taking ScreenShot
def take_screenshot():
    """
    Takes a screenshot and saves it to the Windows default screenshot folder.
    """
    speak("What would you like to name the screenshot?", text_widget)
    name = takeCommand().lower()
    img = pyautogui.screenshot()
    screenshot_folder = os.path.join(os.environ["USERPROFILE"], "Pictures", "Screenshots")
    if not os.path.exists(screenshot_folder):
        os.makedirs(screenshot_folder)
    screenshot_path = os.path.join(screenshot_folder, f"{name}.png")
    img.save(screenshot_path)
    speak(f"Screenshot saved as {name}", text_widget)
    
    # Open the screenshot
    os.startfile(screenshot_path)

#email
# Define function to send email
def sendEmail(to, content):
    context = ssl.create_default_context()
    server = smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context)
    #server.ehlo()
    #server.starttls()
    server.login(email, email_password)
    server.sendmail(email, to, content)
    server.quit()

def send_email():
    try:
        # Get the recipient's email address
        speak("To whom would you like to send the email?", text_widget)
        to = takeCommand().lower()
        to = to.replace("at the rate","@").replace(" ","")

        # Confirm the recipient's email address
        speak(f"Is this the correct email address, {to}?", text_widget)
        confirm = takeCommand()
        if 'yes' not in confirm.lower():
            speak("Please provide the correct email address.", text_widget)
            to = takeCommand().lower()
            to = to.replace("at the rate","@").replace(" ","")

        # Get the email content
        speak("What should I write in the mail?",text_widget)
        content = takeCommand()

        # Confirm the email content
        speak(f"Is this the email content you would like to send: {content}?", text_widget)
        confirm = takeCommand()
        if 'yes' not in confirm.lower():
            speak("Please provide the email content.", text_widget)
            content = takeCommand()

        # Send the email
        sendEmail(to, content)
        speak("Email has been sent.", text_widget)
    except Exception as e:
        print(e)
        speak("Sorry. I am not able to send this email.", text_widget)

#Chat GPT Mode
def chat_gpt_mode():
    """
    Activates Chat GPT mode for virtual assistant.
    """
    try:
        speak("Activating chatgpt mode.", text_widget)
        while True:
            # Listening
            query = takeCommand().lower()

            if "disable" in query:
                speak("Disabling Chat GPT mode.", text_widget)
                break

            try:
                response = client.completions.create(
                    model="text-davinci-003",
                    prompt=query,
                    max_tokens=50,
                    n=1,
                    temperature=0.5
                )
                message = response.choices[0].text.strip()
                speak(message, text_widget)

            except Exception as e:
                speak(f"Sorry, I am not able to understand. {str(e)}", text_widget)
                continue

    except Exception as e:
        speak(f"Sorry, some error occurred. {str(e)}", text_widget)

import google.generativeai as genai

def gpt_mode():
    """
    Activates Gemini Chat Mode for the virtual assistant.
    """
    try:
        genai.configure(api_key=gemini_key)

        model = genai.GenerativeModel('gemini-2.0-flash')

        speak("Activating Gemini Chat Mode.", text_widget)
        while True:
            query = takeCommand().lower()

            if "disable" in query:
                speak("Disabling Gemini Chat Mode.", text_widget)
                break

            try:
                response = model.generate_content(query)
                message = response.text.strip()
                speak(message, text_widget)

            except Exception as e:
                speak(f"Sorry, I encountered an issue. {str(e)}", text_widget)
                continue

    except Exception as e:
        speak(f"Sorry, something went wrong initializing Gemini. {str(e)}", text_widget)


# GPT fallback
def gpt_fallback(query, text_widget):
    try:
        genai.configure(api_key=gemini_key)

        model = genai.GenerativeModel('gemini-2.0-flash')
        response = model.generate_content(query)

        answer = response.text.strip()
        return answer

    except Exception as e:
        speak("Something went wrong with Gemini. Please try again later.", text_widget)
        return f"Error: {e}"

#Calculator
def calculator(query):
    arithmetic = query.lower().replace("friday", "").replace("calculate", "")
    if "plus" in arithmetic or "add" in arithmetic or "+" in arithmetic:
        operands = re.findall(r'\d+', arithmetic)
        if len(operands) != 2:
            speak("Sorry, I did not understand that arithmetic expression.", text_widget)
            return
        result = int(operands[0]) + int(operands[1])
        speak(f"The sum of {operands[0]} and {operands[1]} is {result}", text_widget)
    elif "minus" in arithmetic or "subtract" in arithmetic or "-" in arithmetic:
        operands = re.findall(r'\d+', arithmetic)
        if len(operands) != 2:
            speak("Sorry, I did not understand that arithmetic expression.", text_widget)
            return
        result = int(operands[0]) - int(operands[1])
        speak(f"The difference of {operands[0]} and {operands[1]} is {result}", text_widget)
    elif "multiply" in arithmetic or "product" in arithmetic or "*" in arithmetic or "into" in arithmetic:
        operands = re.findall(r'\d+', arithmetic)
        if len(operands) != 2:
            speak("Sorry, I did not understand that arithmetic expression.", text_widget)
            return
        result = int(operands[0]) * int(operands[1])
        speak(f"The product of {operands[0]} and {operands[1]} is {result}", text_widget)
    elif "divide" in arithmetic or "/" in arithmetic:
        operands = re.findall(r'\d+', arithmetic)
        if len(operands) != 2:
            speak("Sorry, I did not understand that arithmetic expression.", text_widget)
            return
        result = int(operands[0]) / int(operands[1])
        speak(f"The division of {operands[0]} and {operands[1]} is {result}", text_widget)
    elif "percentage" in arithmetic or "percent" in arithmetic or "%" in arithmetic:
        operands = re.findall(r'\d+', arithmetic)
        if len(operands) != 2:
            speak("Sorry, I did not understand that arithmetic expression.", text_widget)
            return
        result = (int(operands[0]) * int(operands[1])) / 100
        speak(f"The {operands[0]} percent of {operands[1]} is {result}", text_widget)
    else:
        speak("Sorry, I did not understand that arithmetic expression.", text_widget)

#Google Search
import re

def GoogleSearch(term):
    # Clean the query
    cleanup_phrases = [
        "friday", "what is", "google search", "how to", "what do you mean by"
    ]
    query = term.lower()
    for phrase in cleanup_phrases:
        query = query.replace(phrase, "")
    query = query.strip()

    if not query:
        speak("Please provide something to search.", text_widget)
        return

    search_url = f"https://www.google.com/search?q={query}"
    webbrowser.open(search_url)

    try:
        response = requests.get(search_url, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        })
        soup = BeautifulSoup(response.content, 'html.parser')

        # Try fetching concise text result
        search_results = soup.find_all('div', class_='BNeawe s3v9rd AP7Wnd')
        results_text = ""

        for result in search_results:
            text = result.text.strip()
            if text and text not in results_text:
                results_text += text + " "

        results_text = results_text.strip()

        if not results_text:
            speak("Sorry, I couldn't find anything useful.", text_widget)
            return

        # Split into sentences safely
        sentences = re.split(r'\. |\? |\! ', results_text)
        if len(sentences) >= 2:
            summary = sentences[0] + ". " + sentences[1] + "."
        elif len(sentences) == 1:
            summary = sentences[0] + "."
        else:
            summary = "Sorry, the result is too short to summarize."

        speak(f"According to your search: {summary}", text_widget)

    except Exception as e:
        speak("There was a problem accessing the search results.", text_widget)
        print("GoogleSearch Error:", str(e))

#Open Website
def open_website():
    try:
     speak("Which website would you like to open?", text_widget)
     website_name = takeCommand().lower().replace(" ","")
     website_url = "https://www." + website_name + ".com"
     webbrowser.open(website_url)
     speak(f"Opened website: {website_url}" , text_widget)
    except sr.UnknownValueError:
     speak("Could not understand audio.", text_widget)
    except sr.RequestError as e:
     speak(f"Could not request results from Google Speech Recognition service {str(e)}", text_widget)

#Typing Mode
def typing_mode():
# Initialize speech recognition and text-to-speech engines
    r = sr.Recognizer()
    engine = pyttsx3.init('sapi5')
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[1].id)
    # Set initial newline flag
    newline = True

    # Print message that typing mode is enabled
    speak('Typing mode enabled',text_widget)
    engine.runAndWait()

    while True:
        with sr.Microphone() as source:
            # Listen for user speech
            r.adjust_for_ambient_noise(source, duration=1)
            speak("Tell me what to type",text_widget)
            audio = r.listen(source)
            
        try:
            # Recognize speech using Google Speech Recognition
            query = r.recognize_google(audio, language='en-in')

            # Print recognized text to console
            print(f"You said: {query}")

            # Determine whether to add a newline or not
            if newline:
                pyautogui.typewrite(query.capitalize())
                newline = False
            else:
                pyautogui.typewrite(query+" ")

            # Check if user wants to exit typing mode
            if 'disable' in query.lower():
                speak('Alright, I am done typing for you. That was fun! Bye bye!',text_widget)
                engine.runAndWait()
                break

            # Check for punctuation commands
            elif 'full stop' in query.lower() or 'period' in query.lower():
                pyautogui.typewrite('. ')
            elif 'comma' in query.lower():
                pyautogui.typewrite(', ')
            elif 'at the rate' in query.lower():
                pyautogui.typewrite('@')

            # Check for newline command
            elif 'new line' in query.lower() and len(query.split()) == 2:
                newline = True
            
            

        except sr.UnknownValueError:
            # Handle unrecognized speech
            speak("Unable to recognize speech",text_widget)

#copy Function
def copy_things():
    pyautogui.hotkey('ctrl', 'c')
    speak("copied.",text_widget)

#paste Function
def paste_things():
    pyautogui.hotkey('ctrl', 'v')
    speak("Pasted.",text_widget)

#Cut_things function 
def cut_things():
    pyautogui.hotkey('ctrl', 'x')
    speak("done",text_widget)

#Tossing a Coin
def toss_coin():
    """
    Simulates a coin toss.
    Returns 'Heads' or 'Tails'.
    """
    result = random.choice(['Heads', 'Tails'])
    speak(result, text_widget)

#password authentication function
def authenticate_user():
    speak("This particular file is password protected.", text_widget)
    speak("Please enter your password to continue.", text_widget)
    password = auth_password 
    hashed_password = hashlib.sha256(password.encode('utf-8')).hexdigest()

    while True:
        pass_input = takeCommand()
        hashed_input = hashlib.sha256(pass_input.encode('utf-8')).hexdigest()
        if hashed_input == hashed_password:
            speak("Access granted.", text_widget)
            return True
        else:
            print(f"Listened password: {pass_input}") # print the password that was listened to
            speak("Access denied. Please try again.", text_widget)

#Medidation exercise function
def meditation_guide():
    # Set the duration of the meditation in seconds
    duration = 300  # 5 minutes
    
    # Define the meditation instructions
    instructions = [
        "Take a comfortable seated position with your spine straight and your feet on the floor.",
        "Close your eyes and take a deep breath in through your nose, filling your lungs with air.",
        "Hold the breath for a few seconds, and then exhale slowly through your mouth, releasing all the air from your lungs.",
        "Repeat this deep breathing pattern, inhaling through your nose and exhaling through your mouth.",
        "As you continue to breathe deeply, focus your attention on your breath.",
        "If your mind wanders, gently bring it back to your breath without judgment.",
        "Continue breathing and focusing on your breath for the next few minutes."
    ]
    
    # Start the meditation guide
    speak("Let's begin the meditation exercise.", text_widget)
    time.sleep(1)
    
    for instruction in instructions:
        speak(instruction, text_widget)
        time.sleep(5)  # Pause for 5 seconds between instructions
    
    # Start the meditation timer
    speak("Now, let's meditate for the next 5 minutes.", text_widget)
    start_time = time.time()
    end_time = start_time + duration
    
    while time.time() < end_time:
        time_remaining = end_time - time.time()
        minutes, seconds = divmod(time_remaining, 60)
        timer_message = f"Time remaining: {int(minutes)} minutes {int(seconds)} seconds."
        speak(timer_message, text_widget)
        time.sleep(30)  # Update the timer every 30 seconds
        
    
    # End the meditation
    speak("The meditation exercise is now over. Take a moment to notice how you feel.", text_widget)

#Quitting function
def exit_friday():
    cool_messages = [
        "See you later, alligator!",
        "Hasta la vista, baby!",
        "Catch you on the flip side!",
        "Adios, amigo!",
        "Until next time, my friend!",
    ]
    message = random.choice(cool_messages)
    speak(message,text_widget)
    pyautogui.hotkey('alt', 'f4')
    exit()

####################################################################################################################
# Features End Here 
####################################################################################################################

def run_friday():
     # Authenticate once at startup
    if not hasattr(run_friday, "authenticated"):
        #Password authentication
        if authenticate_user():
            run_friday.authenticated = True
            # Call the speak function from FRIDAY
            speak("Activating", text_widget)
            hour = datetime.datetime.now().hour
            if hour >= 4 and hour < 12:
                speak("Good morning!", text_widget)
            elif hour >= 12 and hour < 18:
                speak("Good afternoon!", text_widget)
            else:
                speak("Good evening!", text_widget)
        else:
            return
         
    # Take one command after wake word
    query = takeCommand().lower()

    # If no input
    if not query or query.strip() == "none":
        speak('Sorry, No input detected. Waiting for wake word again...',text_widget)
        return

    log_query(query)

    # Search Wikipedia
    if 'wikipedia' in query:
        speak('Searching Wikipedia...', text_widget)
        query = query.replace("wikipedia", "").replace("about","").replace("for","").replace("friday","").replace("search","")
        results = wikipedia.summary(query, sentences=2)
        speak("According to Wikipedia:", text_widget)
        speak(results, text_widget)

    # Open youtube
    elif 'open youtube' in query:
        webbrowser.open("youtube.com")
        speak("Opening YouTube...", text_widget)

    # Open google
    elif 'open google' in query:
        webbrowser.open("google.com")
        speak("Opening Google...", text_widget)

    # Open stackoverflow
    elif 'open stackoverflow' in query:
        webbrowser.open("stackoverflow.com")
        speak("Opening Stack Overflow...", text_widget)
    
    # Open website
    elif 'open website' in query:
        open_website()
    
    #googleSearch
    elif 'google search' in query:
        GoogleSearch(query)

    #Chat GPT mode
    elif 'chat gpt' in query:
        chat_gpt_mode()
    
    #GPT mode
    elif 'gpt' in query:
        gpt_mode()

    # Play a song
    elif 'song' in query:
        play_song()

    # Get the time
    elif 'time' in query:
        strTime = datetime.datetime.now().strftime("%H:%M:%S")
        speak(f"The time is {strTime}", text_widget)

    # Send email
    elif 'email' in query:
        send_email()
    
    #Know weather
    elif 'weather' in query:
        run_get_weather()
    
    #Recipies
    elif 'how to cook' in query:
        dish = query.lower().replace("friday","").replace("how to cook ","")
        how_to_make(dish)

    #Youtube Search
    elif 'youtube' in query:
        YouTubeSearch(query)

    #Joke
    elif 'joke' in query:
        ai_joke()

    #Whatsapp Message
    elif 'whatsapp' in query:
        send_whatsapp_message()
    

    #Window Automation: Shut Down
    elif 'shutdown' in query:
        shut_down()
    
    #Window Automation : Restart
    elif "restart" in query:
        restart()
    
    #Window Automation : Checking Battery Level
    elif "check battery" in query:
        check_battery()
    
    #Window Automation: ScreenShot
    elif "take screenshot" in query:
        take_screenshot()

    # Window automation: Open basic applications
    # NotePad
    elif "open notepad" in query:
        open_notepad()
    # Word
    elif "open word" in query:
        open_word()
    #Excel
    elif "open excel" in query:
        open_excel()
    #PowerPoint
    elif "open powerpoint" in query:
        open_powerpoint()
    #Paint
    elif "open paint" in query:
        open_paint()
    #Calculator
    elif "open calculator" in query:
        open_calc()
    #cmd
    elif "open cmd" in query:
        open_cmd()
    #Photos
    elif "open photos" in query:
        open_photos()
    #Camera
    elif "open camera" in query:
        open_camera()
    #Spotify
    elif "open spotify" in query:
        open_spotify()
    
    #Window Automation: Closing Applications like chrome, brave, notepad, word, excel, powerpoint, paint, calculator and cmd
    elif "close" in query:
        pyautogui.hotkey('alt', 'f4')

    #Copy
    elif "copy" in query:
        copy_things()

    #Cut
    elif"cut" in query:
        cut_things()

    #Paste
    elif"paste"in query:
        paste_things()

    #Typing mode
    elif"typing mode" in query:
        typing_mode()

    #Toss a coin
    elif"toss a coin" in query:
        toss_coin()

    #Calculator
    elif"calculate" in query:
        calculator(query)

    # Meditation Guide
    elif 'meditation guide' in query:
        meditation_guide(text_widget)

    #exiting from friday
    elif any(word in query.lower() for word in ["close", "exit", "bye"]):
        exit_friday()
        

    # Chat with Friday using patterns or fallback to GPT & logging Unhandled queries for future
    else:
        handled = False
        for i in range(len(patterns)):
            for j in range(len(patterns[i])):
                if patterns[i][j] in query:
                    response = random.choice(responses[i])
                    speak(response, text_widget)
                    handled = True
                    break
            if handled:
                break

        if query != "none" and not handled:
            log_unhandled_query(query)
            speak("Let me think about that...", text_widget)
            gpt_response = gpt_fallback(query, text_widget)
            speak(gpt_response, text_widget)
        
        speak("Since you don't have any commands as of now, say 'Hey Friday' to wake me again.", text_widget)

    # After command finishes, wait for wake word again
    threading.Thread(target=listen_for_wake_word).start()

# Button to start Friday
button = Button(
    window,
    text="Start",
    bg="#4CAF50",
    fg="#FFFFFF",
    command=lambda: threading.Thread(target=run_friday).start()
)
button.place(x=50.0, y=320.0, width=120.0, height=35.0)

window.mainloop()


