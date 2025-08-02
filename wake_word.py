import speech_recognition as sr

def listen_for_wake_word(wake_word="kate"):
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening for wake word...")
        while True:
            audio = r.listen(source, phrase_time_limit=3)
            try:
                text = r.recognize_google(audio).lower()
                if wake_word in text:
                    print("Wake word detected!")
                    return True
            except Exception:
                continue