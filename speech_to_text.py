
from RealtimeSTT import AudioToTextRecorder

def main():
    print("🎤 Speak...")

    recorder = AudioToTextRecorder()

    while True:
        text = recorder.text()

        if text:
            print("You said:", text)

if __name__ == "__main__":
    main()