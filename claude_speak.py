import pyttsx3
import sys

def speak_message(message):
    """Speak a message using text-to-speech"""
    try:
        engine = pyttsx3.init()
        
        # Set speech rate (slower)
        rate = engine.getProperty('rate')
        engine.setProperty('rate', rate - 50)
        
        # Set volume
        volume = engine.getProperty('volume')
        engine.setProperty('volume', 0.8)
        
        print(f"Speaking: {message}")
        engine.say(message)
        engine.runAndWait()
        
    except Exception as e:
        print(f"Speech failed: {e}")
        print(f"Message was: {message}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        message = " ".join(sys.argv[1:])
        speak_message(message)
    else:
        speak_message("Task completed successfully!")