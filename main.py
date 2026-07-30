import logging
import os
import traceback

from dotenv import load_dotenv
import cohere
from RealtimeSTT import AudioToTextRecorder
from RealtimeTTS import TextToAudioStream, SystemEngine

import threading

tts_lock = threading.Lock()


class _SuppressShutdownPipeNoise(logging.Filter):
    """RealtimeSTT's transcription worker logs a harmless BrokenPipeError
    spam while its pipe is torn down during shutdown (Windows-only quirk)."""

    def filter(self, record: logging.LogRecord) -> bool:
        return "Error receiving data from connection" not in record.getMessage()


logging.getLogger().addFilter(_SuppressShutdownPipeNoise())


load_dotenv()

co = cohere.ClientV2(api_key=os.environ["COHERE_API_KEY"])
tts_stream = TextToAudioStream(SystemEngine())


def ask_llm(user_text: str) -> str:
    response = co.chat(
        model="command-a-03-2025",
        messages=[{"role": "user", "content": user_text}],
        request_options={"timeout_in_seconds": 15},
    )
    return response.message.content[0].text


def handle_utterance(text: str) -> None:
    if not text.strip():
        return
    print(f"You said: {text}")
    try:
        reply = ask_llm(text)
    except Exception:
        traceback.print_exc()
        print("Assistant: (couldn't reach Cohere, check network/firewall/VPN)")
        return
    print(f"Assistant: {reply}")
    with tts_lock:
        tts_stream.feed(reply)
        tts_stream.play()


def main() -> None:
    recorder = AudioToTextRecorder()
    print("Voice assistant ready. Speak into the microphone (Ctrl+C to quit).")
    try:
        while True:
            recorder.text(handle_utterance)
    except KeyboardInterrupt:
        print("\nExiting.")
    finally:
        recorder.shutdown()


if __name__ == "__main__":
    main()
