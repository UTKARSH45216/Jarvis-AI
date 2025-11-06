import sys
import os
import subprocess

# Small helper that speaks text using win32com if available, otherwise via PowerShell System.Speech.
# Accepts text via argv or stdin.

def main():
    if len(sys.argv) > 1:
        text = ' '.join(sys.argv[1:])
    else:
        text = sys.stdin.read()

    if not text:
        return

    # Try win32com first
    try:
        import win32com.client
        sapi = win32com.client.Dispatch("SAPI.SpVoice")
        sapi.Speak(text)
        return
    except Exception:
        pass

    # Fallback: call PowerShell System.Speech and pass text via stdin
    try:
        ps_command = "Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Speak([Console]::In.ReadToEnd())"
        # Note: Use subprocess.run and pass input bytes
        subprocess.run(["powershell", "-Command", ps_command], input=text.encode('utf-8'))
        return
    except Exception:
        pass

    # If everything fails, print to console
    print(text)

if __name__ == '__main__':
    main()
