import speech_recognition as sr
import pyttsx3
import datetime
import webbrowser
import os
import sys
import pyjokes
import platform
# Global flag to force using Windows SAPI for TTS (can be set from CLI arg)
force_sapi = False
from subprocess import Popen, PIPE
import shlex

# Simple voice-controlled assistant (Jarvis 2.0) - starter
# Requirements: SpeechRecognition, pyttsx3, PyAudio (or use pipwin to install on Windows), pyjokes

# Initialize TTS engine (pyttsx3). We'll fall back to SAPI via win32com if this fails.
engine = None
try:
    engine = pyttsx3.init()
    engine.setProperty('rate', 160)
    voices = engine.getProperty('voices')
    if voices:
        try:
            engine.setProperty('voice', voices[0].id)
        except Exception:
            pass
except Exception:
    engine = None


def speak(text: str):
    """Speak text using pyttsx3 if available, otherwise try SAPI (win32com).

    Falls back to printing if no TTS is available.
    """
    # ensure we refer to the module-level engine variable
    global engine
    print("Jarvis:", text)
    print(f"[DEBUG] TTS backends: pyttsx3={'yes' if engine else 'no'}, platform={platform.system()}, force_sapi={force_sapi}")
    # Primary: pyttsx3
    if engine:
        try:
            # try a clean stop first (handles some driver brief-lock cases)
            try:
                engine.stop()
            except Exception:
                pass
            engine.say(text)
            engine.runAndWait()
            return
        except Exception as e:
            print(f"pyttsx3 error: {e}")
            # Attempt one re-init (some systems lose the audio driver connection after PyAudio usage)
            try:
                engine = pyttsx3.init()
                engine.setProperty('rate', 160)
                voices = engine.getProperty('voices')
                if voices:
                    try:
                        engine.setProperty('voice', voices[0].id)
                    except Exception:
                        pass
                engine.say(text)
                engine.runAndWait()
                return
            except Exception as e2:
                print(f"pyttsx3 re-init failed: {e2}")

    # Fallback / alternative: spawn a separate process to speak (avoids audio-device locks)
    try:
        worker = os.path.join(os.path.dirname(__file__), 'tts_worker.py')
        if os.path.exists(worker):
            # Launch worker and pass text via stdin to avoid complex quoting
            p = Popen([sys.executable, worker], stdin=PIPE)
            try:
                p.stdin.write(text.encode('utf-8'))
                p.stdin.close()
            except Exception:
                pass
            return
    except Exception as e:
        print(f"TTS worker spawn failed: {e}")

    # Last resort: if no worker and on Windows try win32com directly
    if platform.system() == 'Windows':
        try:
            import win32com.client
            sapi = win32com.client.Dispatch("SAPI.SpVoice")
            sapi.Speak(text)
            return
        except Exception as e:
            print(f"SAPI direct failed: {e}")

    print("[DEBUG] No TTS available; printed instead.")
    return


def listen(timeout: int = 5, phrase_time_limit: int = 6) -> str:
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.7)
        print("Listening...")
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except sr.WaitTimeoutError:
            return ""
    try:
        text = r.recognize_google(audio)
        print("You:", text)
        return text.lower()
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as e:
        speak("Sorry, speech recognition service is unavailable.")
        print(f"Recognition error: {e}")
        return ""


def tell_time():
    now = datetime.datetime.now()
    time_str = now.strftime('%I:%M %p')
    speak(f"The time is {time_str}")


def open_website_or_app(target: str):
    # if looks like a URL or contains common site name -> open web
    if any(k in target for k in ['http', 'www', '.com', 'search', 'youtube', 'google']):
        if not target.startswith('http'):
            if ' ' in target:
                target = target.replace(' ', '')
            target = 'https://' + target
        speak(f"Opening {target}")
        webbrowser.open(target)
        return

    # Attempt to open an application by name (Windows)
    speak(f"Trying to open {target}")
    try:
        # basic heuristics: try startfile for known apps or use start command
        os.startfile(target)
    except Exception:
        # fallback: try common program files locations (best-effort)
        possible = [
            rf"C:\Program Files\{target}\{target}.exe",
            rf"C:\Program Files (x86)\{target}\{target}.exe",
        ]
        for p in possible:
            if os.path.exists(p):
                os.startfile(p)
                return
        speak("I couldn't find that application. I can open websites though.")


def web_search(query: str):
    speak(f"Searching the web for {query}")
    url = 'https://www.google.com/search?q=' + query.replace(' ', '+')
    webbrowser.open(url)


def handle_command(command: str):
    if not command:
        return

    # Wake word detection
    if 'jarvis' in command:
        # remove wake word
        command = command.replace('jarvis', '').strip()
    else:
        # ignore if no wake word present – keep this behavior so Jarvis doesn't respond to everything
        return

    if command in ('', 'hello', 'hi'):
        speak('Yes?')
        return

    if 'time' in command:
        tell_time()
        return

    if 'open' in command:
        # examples: "open youtube" or "open visual studio code"
        target = command.replace('open', '').strip()
        if target:
            open_website_or_app(target)
        else:
            speak('What should I open?')
        return

    if command.startswith('search'):
        q = command.replace('search', '').strip()
        if q:
            web_search(q)
        else:
            speak('What do you want me to search for?')
        return

    if 'joke' in command:
        joke = pyjokes.get_joke()
        speak(joke)
        return

    if any(k in command for k in ('exit', 'quit', 'stop', 'goodbye')):
        speak('Goodbye!')
        sys.exit(0)

    # fallback
    speak("Sorry, I didn't understand that command. I can tell the time, open websites or apps, search the web, and tell jokes.")


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Jarvis 2.0 - Voice Assistant')
    parser.add_argument('--test-tts', action='store_true', help='Run a short TTS test and exit')
    parser.add_argument('--force-sapi', action='store_true', help='Force using Windows SAPI (pywin32) for TTS')
    args = parser.parse_args()

    # apply CLI option to the module-level variable
    force_sapi = bool(args.force_sapi)

    if args.test_tts:
        speak('This is a test. If you hear me, TTS is working.')
        sys.exit(0)

    speak('Jarvis initialized and ready. Say Jarvis followed by a command.')
    try:
        while True:
            text = listen()
            handle_command(text)
    except KeyboardInterrupt:
        speak('Shutting down')
        sys.exit(0)
