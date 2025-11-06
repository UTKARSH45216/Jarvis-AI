# Jarvis 2.0 — Voice-Controlled Desktop Assistant (starter)

This is a minimal starter for a voice-controlled desktop assistant (Jarvis 2.0) for Windows.

Features included:
- Wake-word activation: say "Jarvis" then a command
- Speech-to-text (Google recognizer via `speech_recognition`)
- Text-to-speech using `pyttsx3`
- Basic commands: time, open (website/app), search, joke, exit

Prerequisites (Windows):
- Python 3.8+ installed
- Microphone set up and accessible to Python

Quick setup (PowerShell):

```powershell
cd 'C:\Users\rajes\Desktop\Voice-Controlled Desktop Assistant (Jarvis 2.0)'
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
# Windows: PyAudio can be tricky; recommended: pip install pipwin; pipwin install pyaudio
pip install pipwin
pipwin install pyaudio
# then install the rest
pip install -r requirements.txt
python main.py
```

Notes and next steps:
- This starter uses the Google Web Speech API via `speech_recognition`. It requires internet. For offline speech recognition, consider Vosk (adds model download and local recognition).
- To improve reliability on Windows, tune microphone levels and `r.adjust_for_ambient_noise` duration in `main.py`.
- If you want a hotkey to start/stop listening, a GUI, or integrations (calendar/email/OpenAI), tell me which and I'll add them.

Troubleshooting TTS (Jarvis doesn't speak)
 - If Jarvis prints text but you don't hear audio, first check `pyttsx3` is installed in your virtual env:
	 ```powershell
	 pip show pyttsx3
	 ```
 - Test TTS quickly with the included test flag:
	 ```powershell
	 python main.py --test-tts
	 ```
	 You should hear: "This is a test. If you hear me, TTS is working." If not, continue.
 - On Windows, `pyttsx3` uses either SAPI5 or other backends. If it fails, the assistant will try a SAPI fallback via `pywin32`.
	 Install it with:
	 ```powershell
	 pip install pywin32
	 ```
 - If the assistant speaks during `--test-tts` but does not speak after a command, try forcing the Windows SAPI backend when launching Jarvis:
	 ```powershell
	 python main.py --force-sapi
	 ```
	 This tells Jarvis to use SAPI directly for TTS which can avoid audio-driver locking problems that sometimes happen after microphone input.
 - If TTS still doesn't work:
	 - Check your system audio and default playback device.
	 - Ensure the Python process has access to audio devices.
	 - As an alternative, I can wire in a different TTS provider (Google TTS, edge-tts, or an Azure/Google cloud voice).

Security/privacy: audio is sent to Google's servers with the default recognizer. Choose Vosk for fully local processing.

Enjoy — say "Jarvis" + command after the script starts.