# VoiceAssistant_ST

## Project Overview

VoiceAssistant_ST is a simple voice assistant that demonstrates the complete workflow of a conversational AI system. The application listens to the user's speech, converts it into text using RealtimeSTT, sends the text to Cohere's Large Language Model to generate a response, and finally converts the response back into speech using RealtimeTTS.

The project is intended as a learning example that shows how Speech-to-Text (STT), a Large Language Model (LLM), and Text-to-Speech (TTS) can be integrated into a single Python application.

---

## System Workflow

```text
        🎤 Microphone
              │
              ▼
     RealtimeSTT (Speech-to-Text)
              │
              ▼
        User Text
              │
              ▼
     Cohere Language Model
              │
              ▼
     Assistant Response
              │
              ▼
 RealtimeTTS (Text-to-Speech)
              │
              ▼
          🔊 Speaker
```

---

## Project Structure

| File | Description |
|------|-------------|
| `main.py` | Main application that combines speech recognition, the language model, and speech synthesis into one workflow. |
| `speech_to_text.py` | Standalone test for converting speech to text using RealtimeSTT. |
| `text_to_speech.py` | Standalone test for converting text into speech using RealtimeTTS. |
| `llm.py` | Standalone test for communicating with the Cohere language model and printing the generated response. |
| `.env` | Stores the private `COHERE_API_KEY`. This file is excluded from Git using `.gitignore`. |

> **Note:** `speech_to_text.py`, `text_to_speech.py`, and `llm.py` are independent testing files used to verify each component separately. The complete application is implemented in `main.py`.

---

# How the Application Works

## 1. Loading Configuration

When the program starts:

- Environment variables are loaded using `load_dotenv()`.
- A Cohere client is created using the API key from `.env`.
- A Text-to-Speech stream is initialized using:

```python
tts_stream = TextToAudioStream(SystemEngine())
```

which uses the operating system's default speech engine.

A `threading.Lock` named `tts_lock` is also created.

The lock guarantees that only one speech synthesis process can run at a time, preventing overlapping audio playback if multiple responses are generated simultaneously.

---

## 2. Suppressing Non-Critical Shutdown Messages

A custom logging filter (`_SuppressShutdownPipeNoise`) suppresses the `BrokenPipeError` message that sometimes appears when RealtimeSTT shuts down on Windows.

This is a known behavior of the library and does not affect the application's functionality.

---

## 3. Main Listening Loop

The application creates:

```python
recorder = AudioToTextRecorder()
```

which continuously listens through the microphone.

Inside an infinite loop:

```python
recorder.text(handle_utterance)
```

RealtimeSTT waits until the user finishes speaking.

Once a complete sentence is detected, the recognized text is passed to `handle_utterance()`.

The application keeps running until the user presses:

```
Ctrl + C
```

At shutdown:

- `"Exiting."` is printed.
- `recorder.shutdown()` is called to release microphone resources safely.

---

## 4. Processing User Speech

For every detected sentence:

- Empty input is ignored.
- The recognized text is printed.
- The text is sent to `ask_llm()`.

If a network error occurs (for example due to firewall, VPN, or internet connectivity):

- The traceback is printed.
- An explanatory message is displayed.
- The application continues running instead of terminating.

When a response is successfully received:

- The assistant's reply is printed.
- The reply is converted to speech using:

```python
tts_stream.feed(reply)
tts_stream.play()
```

The playback occurs inside `tts_lock` to ensure that speech output never overlaps.

---

## 5. Language Model Request

The `ask_llm()` function sends the user's message to Cohere using:

```python
command-a-03-2025
```

A timeout of **15 seconds** is used to avoid waiting indefinitely.

The function returns:

```python
response.message.content[0].text
```

which is the assistant's generated response.

---

# Running the Project

Activate the existing virtual environment:

```bash
.venv310\Scripts\activate
```

Run the application:

```bash
python main.py
```

---

# Requirements

## Python Version

```
Python 3.10 or later
```

## Dependencies

```bash
pip install python-dotenv cohere RealtimeSTT RealtimeTTS
```

Libraries used:

- python-dotenv
- cohere
- RealtimeSTT
- RealtimeTTS

---

# Expected Log Messages

Some log files such as:

- `realtimestt.log`
- `scratch_main_run.log`

may contain warnings or previous experimental errors.

These messages do **not** affect the normal execution of the application and can safely be ignored if the assistant works correctly.

Similarly, the Windows `BrokenPipeError` shown during shutdown is a known behavior of RealtimeSTT and does not indicate a program failure.

---

# Current Limitations

- Internet access is required to communicate with the Cohere API.
- Speech recognition accuracy depends on microphone quality and background noise.
- The project uses the operating system's default TTS engine, so the generated voice may differ between Windows, Linux, and macOS.
- The application processes one request at a time and does not maintain long conversation history.

---

# Future Improvements

Possible future enhancements include:

- Conversation history (multi-turn dialogue).
- Wake word detection.
- Support for local Large Language Models.
- Multiple selectable TTS voices.
- Graphical User Interface (GUI).
- Streaming LLM responses.
- Better error recovery and retry mechanisms.

---

# Security Notice

The `.env` file contains the private Cohere API key.

The file is excluded from Git using `.gitignore`, but it should never be uploaded to a public repository or shared with others.

If the API key is ever exposed, it is recommended to rotate (regenerate) the key immediately from the Cohere dashboard.