<div align="center">

# 🎙️ JARVIS

**A Windows voice assistant with a dry sense of humour.**

![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![Speech](https://img.shields.io/badge/Speech-faster--whisper-0F766E?style=flat-square)
![Version](https://img.shields.io/badge/Voice-6-7048B6?style=flat-square)

[Voice commands](#voice-commands) · [Quick start](#quick-start) · [How it works](#how-it-works) · [Privacy](#privacy)

</div>

> **You** — “Jarvis, open Calculator.”  
> **Jarvis** — “Opening Calculator. I’ll tell everyone you were doing calculus.”

I built JARVIS to keep my hands on the keyboard and my attention on the task. It runs in the Windows system tray, listens for a wake word, and shows a small **J** in the corner when it’s active. I can pull up a project folder, dictate a paragraph, or ask a coding question without opening the assistant window.

The part I use most is being able to **interrupt an explanation**. Say “Wait” while JARVIS is speaking, try the code yourself, then say “Continue” to pick up where you left off.

## Voice commands

Start with **“Jarvis”**, **“Ultron”**, or **“Hey buddy”**. After most replies, you have 20 seconds to ask a follow-up without repeating the wake word.

| Try saying | What happens |
| --- | --- |
| “Open YouTube in Chrome” | Opens the site in your chosen browser. |
| “Open my résumé PDF” | Searches common Windows folders and asks you to choose if several files match. |
| “Open the Final Project folder in Documents” | Narrows the search to Documents. |
| “Explain recursion using Python” | Sends the question to your configured AI model and reads the answer aloud. |
| “Search YouTube for Python tutorials” → “Play the first one” | Shows results, then attempts to play the first video. |
| “Play Believer by Imagine Dragons on Spotify” | Tries the first matching track in Spotify’s web player. |
| “Start dictation” → “Stop dictation” | Types your speech into the focused text field in Notepad, Chrome, or Edge. |
| “Serious mode” → “Sarcasm on” | Switches between direct answers and playful replies. |
| “Go to sleep” | Clears the recent chat context and returns to wake-word listening. |

**Watch the J**  🟢 Listening  ·  🟡 Thinking  ·  🔵 Speaking  ·  🟣 Dictating  ·  ⚪ Waiting for a wake word

After 30 minutes of inactivity, JARVIS says goodbye and hides the indicator. Use **Pause microphone** in the tray menu to stop listening entirely.

## Quick start

You’ll need 64-bit Windows 10 or 11, a microphone, speakers or headphones, and internet access for the initial downloads. Python 3.12 is recommended. Setup can install it through Windows Package Manager.

1. Download or clone the full project. Open the folder containing `Setup.cmd`, `Start.cmd`, and `assistant.py`.
2. Run **Setup.cmd**. It creates a Python environment, installs dependencies, and downloads the initial English speech model.
3. For AI chat, start FreeLLMAPI. In the chat setup window, enter your local base URL ending in `/v1`, an available model ID, and your unified key. Select **Test and save**. Run `Setup Chat.cmd` later to change providers or models.
4. Find the **J** near the Windows clock. Open the panel and try **Test voice** and **Test mic**. The mic test only displays a transcript. Finish the test, then say **“Jarvis, open Calculator.”**
5. Use **Start.cmd** for future launches or enable **Run in background at Windows sign-in**.

<details>
<summary><strong>Optional · Enable YouTube and Spotify playback</strong></summary>

1. Open `chrome://extensions` in the Chrome profile JARVIS uses.
2. Enable **Developer mode**, click **Load unpacked**, and select the **JarvisMedia** folder containing `manifest.json` and `play.js`.
3. Sign in to Spotify’s web player if needed. Try “Jarvis, play some music.”

Search opens a results page. Play attempts the first match, which may be a cover or a different video. If autoplay is blocked, click **Jarvis • Click to play** or the player’s own Play button. “Wait” and “Continue” control the assistant’s speech, not media playback.

</details>

<details>
<summary><strong>Optional · Try dictation or add an app</strong></summary>

**Dictation** — Click inside a blank Notepad document, say “Jarvis, start dictation,” and wait for the purple J. Speak in short phrases. Say “Stop dictation” on its own. Switching windows or staying silent for 90 seconds ends dictation. Always check the cursor before speaking, especially in a browser.

**App shortcuts** — Put a trusted Windows shortcut in the `Shortcuts` folder. For example, name it `Spotify.lnk` and say “Jarvis, open Spotify.” This launches the desktop app. Song requests use the web player.

</details>

## How it works

JARVIS transcribes English speech locally. Python handles supported commands directly. General questions go through FreeLLMAPI to your selected model, with up to six recent exchanges for context.

```mermaid
flowchart TD
    A["Microphone"] --> B["Local transcription with faster-whisper"]
    B --> C{"Listening mode"}
    C -->|Dictation| D["Focused text field"]
    C -->|Voice command| E{"Command recognised?"}
    E -->|Yes| F["Windows or browser action"]
    E -->|No| G["FreeLLMAPI and selected model"]
    F --> H["Windows spoken reply"]
    G --> H
```

| Component | Responsibility |
| --- | --- |
| `assistant.py` | Microphone capture, speech playback, tray menu, and floating indicator |
| `core.py` | Command matching, conversation history, browser selection, and humour |
| `router.py` | FreeLLMAPI connection and Windows-protected settings |
| `local_files.py` | File and folder searches by name |
| `dictation.py` | Text entry and foreground window checks |
| `JarvisMedia/` | Chrome extension for YouTube and Spotify playback |

## Privacy

- Speech recognition runs on your computer. The configured AI provider may receive questions and recent conversation text. Browser searches go to the selected website.
- Keep API keys, `router.bin`, your local `.venv`, and personal shortcuts out of Git. Each user should configure their own key.
- Nearby voices can trigger JARVIS. Pause the microphone when you need privacy. Avoid dictating passwords or sensitive details into web pages.

## Troubleshooting

| Symptom | First thing to check |
| --- | --- |
| JARVIS misses the first few words | Select the correct microphone and compare **Test mic** with a normal command. Try saying “Jarvis” first and waiting for the reply. |
| JARVIS hears its own voice | Try headphones, especially when testing interruptions. |
| Apps open but chat fails | Check that FreeLLMAPI is running, then verify the port, model ID, and provider quota in **Setup Chat**. |
| YouTube stops at search results | Check that Jarvis Media is enabled in the same Chrome profile. Reload the extension after an update. |

---

**Built by Akash Angadi** · Computer Science & Engineering
