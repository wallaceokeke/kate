import pyttsx3
import speech_recognition as sr
import webbrowser
import time
import random
from collections import deque
import pygetwindow as gw
import pyautogui
import threading

from user_manager import load_user, log_interaction, save_user
from security import secure_user_file
from audio_control import set_system_volume
from wake_word import listen_for_wake_word
from db_manager import (
    init_db,
    add_user,
    update_user,
    log_history,
    get_user,
    get_best_song_type,
    get_q_value,
    set_q_value,
)

try:
    from transformers import pipeline

    sentiment_pipeline = pipeline("sentiment-analysis")
except Exception as e:
    print("Error loading sentiment pipeline:", e)
    sentiment_pipeline = None

engine = pyttsx3.init()
voices = engine.getProperty("voices")
for voice in voices:
    if "female" in voice.name.lower() or "zira" in voice.name.lower():
        engine.setProperty("voice", voice.id)
        break

VOICE_PROPS = {
    "neutral": {"rate": 180, "volume": 1.0},
    "happy": {"rate": 210, "volume": 1.0},
    "sad": {"rate": 140, "volume": 0.7},
    "calm": {"rate": 160, "volume": 0.9},
    "excited": {"rate": 230, "volume": 1.0},
    "concerned": {"rate": 150, "volume": 0.8},
}

MOOD_GENRES = {
    "happy": ["Pop", "Dance", "Reggae"],
    "sad": ["Soul", "Blues", "Acoustic"],
    "bored": ["Rock", "Hip-Hop", "Jazz"],
    "neutral": ["Indie", "Classical", "Ambient"],
    "calm": ["Chillout", "Lo-fi", "Instrumental"],
}

SONGS_DB = {
    "Pop": [
        ("Happy - Pharrell Williams", "https://www.youtube.com/watch?v=ZbZSe6N_BXs")
    ],
    "Dance": [
        ("Uptown Funk - Bruno Mars", "https://www.youtube.com/watch?v=OPf0YbXqDm0")
    ],
    "Reggae": [
        (
            "Three Little Birds - Bob Marley",
            "https://www.youtube.com/watch?v=LanCLS_hIo4",
        )
    ],
    "Soul": [
        (
            "A Change Is Gonna Come - Sam Cooke",
            "https://www.youtube.com/watch?v=wEBlaMOmKV4",
        )
    ],
    "Blues": [
        (
            "The Thrill Is Gone - B.B. King",
            "https://www.youtube.com/watch?v=4fk2prKnYnI",
        )
    ],
    "Acoustic": [
        (
            "Tears in Heaven - Eric Clapton",
            "https://www.youtube.com/watch?v=JxPj3GAYYZ0",
        )
    ],
    "Rock": [
        (
            "Can't Stop - Red Hot Chili Peppers",
            "https://www.youtube.com/watch?v=8DyziWtkfBw",
        )
    ],
    "Hip-Hop": [
        ("Lose Yourself - Eminem", "https://www.youtube.com/watch?v=_Yhyp-_hX2s")
    ],
    "Jazz": [
        ("Take Five - Dave Brubeck", "https://www.youtube.com/watch?v=vmDDOFXSgAs")
    ],
    "Indie": [
        ("Skinny Love - Bon Iver", "https://www.youtube.com/watch?v=ssdgFoHLwnk")
    ],
    "Classical": [
        ("Moonlight Sonata - Beethoven", "https://www.youtube.com/watch?v=4Tr0otuiQuU")
    ],
    "Ambient": [
        ("Weightless - Marconi Union", "https://www.youtube.com/watch?v=UfcAVejslrU")
    ],
    "Chillout": [
        ("Sunset Lover - Petit Biscuit", "https://www.youtube.com/watch?v=Y6RRHwSKLYI")
    ],
    "Lo-fi": [("Snowman - WYS", "https://www.youtube.com/watch?v=ZlXlVdu7Gdk")],
    "Instrumental": [
        ("River Flows In You - Yiruma", "https://www.youtube.com/watch?v=7maJOI3QMu0")
    ],
}

song_memory = deque()
last_song = None


def set_voice_mood(mood):
    props = VOICE_PROPS.get(mood, VOICE_PROPS["neutral"])
    engine.setProperty("rate", props["rate"])
    engine.setProperty("volume", props["volume"])
    if mood == "sad":
        set_system_volume(0.3)
    elif mood == "happy":
        set_system_volume(0.8)
    elif mood == "excited":
        set_system_volume(1.0)
    else:
        set_system_volume(0.5)


def speak(text, mood="neutral"):
    jovial_responses = {
        "happy": [
            "Yay! Let's dance together!",
            "I'm so glad you're happy! Let's keep the good vibes going!",
            "Woohoo! This is going to be fun!",
        ],
        "sad": [
            "I'm here for you. Let's find something to lift your spirits.",
            "Sending you a virtual hug. Let's listen to something soothing.",
            "It's okay to feel sad. I'll play something gentle for you.",
        ],
        # ...add more moods...
    }
    if mood in jovial_responses:
        text = random.choice(jovial_responses[mood]) + " " + text
    set_voice_mood(mood)
    print(f"Kate ({mood}): {text}")
    engine.say(text)
    engine.runAndWait()


def listen():
    r = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print("Listening...")
            audio = r.listen(source, phrase_time_limit=6)
            text = r.recognize_google(audio)
            print(f"You: {text}")
            return text.lower()
    except (sr.UnknownValueError, sr.RequestError, OSError):
        print("Sorry, I didn't catch that. Please type your response:")
        return input("You (typing): ").lower()


def detect_mood_with_hf(text):
    if sentiment_pipeline is None:
        return "neutral"
    try:
        result = sentiment_pipeline(text)[0]
        label = result["label"].lower()
        if label == "positive":
            return "happy"
        elif label == "negative":
            return "sad"
        else:
            return "neutral"
    except Exception:
        return "neutral"


def open_youtube(url):
    webbrowser.open(url)


def add_song_to_memory(title):
    now = time.time()
    song_memory.append((now, title))
    while song_memory and now - song_memory[0][0] > 1800:
        song_memory.popleft()


def get_recent_songs():
    if not song_memory:
        return "You haven't played any songs recently."
    return "Recent songs: " + ", ".join([s[1] for s in song_memory])


def get_genre_suggestions(mood):
    genres = MOOD_GENRES.get(mood, MOOD_GENRES["neutral"])
    random.shuffle(genres)
    return genres


def close_youtube_tab():
    for w in gw.getAllTitles():
        if "youtube" in w.lower():
            try:
                win = gw.getWindowsWithTitle(w)[0]
                win.close()
                return True
            except Exception:
                continue
    return False


def skip_youtube_ad():
    time.sleep(5)
    try:
        button = pyautogui.locateOnScreen("skip_ad_button.png", confidence=0.8)
        if button:
            pyautogui.click(button)
            return True
    except Exception:
        pass
    return False


def handle_command(command, user, mood):
    if "another" in command or "next" in command:
        return "next_song"
    elif "close tab" in command or "close youtube" in command:
        closed = close_youtube_tab()
        if closed:
            speak("I've closed the YouTube tab for you!", mood="neutral")
        else:
            speak("No YouTube tab found to close.", mood="neutral")
        return "closed"
    elif "increase volume" in command:
        set_system_volume(1.0)
        speak("Volume increased to the max!", mood="excited")
        return "volume"
    elif "skip ad" in command:
        skipped = skip_youtube_ad()
        if skipped:
            speak("Skipped the ad for you!", mood="happy")
        else:
            speak("Couldn't find a skip button right now.", mood="neutral")
        return "skip_ad"
    elif "what can you do" in command or "help" in command:
        speak(
            "You can say: play another, close tab, increase volume, skip ad, or ask for recent songs.",
            mood="happy",
        )
        return "help"
    elif "recent songs" in command:
        recent = get_recent_songs()
        speak(recent, mood="calm")
        return "recent"
    return None


def check_user_mood_pattern(user):
    recent = user["history"][-5:]
    moods = [entry["mood"] for entry in recent]
    if moods.count("sad") >= 2:
        speak(
            "I've noticed you've been feeling sad. Are you okay? Would you like something uplifting?",
            mood="concerned",
        )
    elif moods.count("angry") >= 2:
        speak(
            "You seem upset lately. Want to try a calming song or something happy?",
            mood="concerned",
        )
    elif moods.count("sad") >= 5:
        speak(
            "You've been sad quite a lot. I'll play something to cheer you up!",
            mood="happy",
        )


def continuous_command_listener(command_queue, stop_event):
    r = sr.Recognizer()
    with sr.Microphone() as source:
        while not stop_event.is_set():
            try:
                audio = r.listen(source, phrase_time_limit=3)
                text = r.recognize_google(audio).lower()
                if any(
                    cmd in text
                    for cmd in [
                        "volume up",
                        "volume down",
                        "next",
                        "stop",
                        "exit",
                        "close tab",
                        "skip ad",
                    ]
                ):
                    command_queue.append(text)
            except Exception:
                continue


def get_best_song_type(user, mood, available_types):
    q_table = user.get("q_table", {})
    mood_q = q_table.get(mood, {})
    if mood_q:
        # Pick the song type with the highest Q-value
        best_type = max(available_types, key=lambda t: mood_q.get(t, 0))
        return best_type
    return random.choice(available_types)


def main():
    import collections

    command_queue = collections.deque()
    stop_event = threading.Event()

    speak("Hello! Who are you? Please say or type your username.", mood="neutral")
    username = listen()
    user = load_user(username)
    secure_user_file(f"users/{username.lower()}.json")

    speak(
        f"Hi {username.capitalize()}! Say 'Kate' when you want to talk.", mood="happy"
    )

    while True:
        listen_for_wake_word("kate")
        if user["last_mood"]:
            speak(
                f"Last time you were {user['last_mood']} and listened to {user.get('last_song_type', 'music')}. How are you feeling today?",
                mood=user["last_mood"],
            )
        else:
            speak("How are you feeling today?", mood="neutral")
        mood = detect_mood_with_hf(listen())
        speak(
            "What type of music would you like? For example: Pop, Jazz, Blues, etc.",
            mood=mood,
        )
        song_type = listen().capitalize()
        available_types = MOOD_GENRES.get(mood, MOOD_GENRES["neutral"])
        if song_type not in available_types:
            song_type = get_best_song_type(username, mood, available_types)
            speak(
                f"I'll pick {song_type} for you based on your mood and history.",
                mood="neutral",
            )
        song_title, song_url = SONGS_DB[song_type][0]
        speak(f"Playing '{song_title}' in the {song_type} style. Enjoy!", mood=mood)
        open_youtube(song_url)
        add_song_to_memory(song_title)

        # Start continuous command listener
        stop_event.clear()
        listener_thread = threading.Thread(
            target=continuous_command_listener, args=(command_queue, stop_event)
        )
        listener_thread.start()

        accepted = False
        start_time = time.time()
        while True:
            if command_queue:
                cmd = command_queue.popleft()
                if "volume up" in cmd:
                    set_system_volume(1.0)
                    speak("Volume up!", mood="excited")
                elif "volume down" in cmd:
                    set_system_volume(0.2)
                    speak("Volume down!", mood="calm")
                elif "next" in cmd:
                    speak("Okay, let's try another song.", mood="neutral")
                    log_interaction(user, mood, song_type, song_title, reward=-1)
                    stop_event.set()
                    listener_thread.join()
                    break
                elif "close tab" in cmd:
                    close_youtube_tab()
                    speak("Closed the YouTube tab.", mood="neutral")
                elif "skip ad" in cmd:
                    skip_youtube_ad()
                    speak("Trying to skip the ad!", mood="happy")
                elif "stop" in cmd or "exit" in cmd:
                    speak("Goodbye!", mood="happy")
                    log_interaction(
                        user, mood, song_type, song_title, reward=1 if accepted else 0
                    )
                    stop_event.set()
                    listener_thread.join()
                    return
            # If song played for 30 seconds, consider it accepted
            if not accepted and time.time() - start_time > 30:
                accepted = True
                speak(
                    "Glad you're enjoying the music! Let me know if you want something else.",
                    mood="happy",
                )
                log_interaction(user, mood, song_type, song_title, reward=1)

                # Update Q-value for the user
                old_q = get_q_value(username, mood, song_type)
                reward = 1  # or -1, depending on user feedback
                alpha = 0.5
                gamma = 0.9
                max_next_q = max(
                    [get_q_value(username, mood, t) for t in available_types], default=0
                )
                new_q = old_q + alpha * (reward + gamma * max_next_q - old_q)
                set_q_value(username, mood, song_type, new_q)
            time.sleep(1)
        # End of song interaction loop


if __name__ == "__main__":
    init_db()
    main()
