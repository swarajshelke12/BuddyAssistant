<div align="center">

<!-- Animated title using SVG -->
<a href="https://github.com/swarajshelke12/BuddyAssistant-">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=36&duration=3000&pause=1000&color=6C63FF&center=true&vCenter=true&width=600&lines=Hey+Buddy%2C+open+Chrome.;Hey+Buddy%2C+search+YouTube.;Hey+Buddy%2C+close+Spotify.;Meet+Buddy+Agent." alt="Typing animation" />
</a>

<br />

<img src="https://readme-typing-svg.demolab.com?font=Inter&weight=400&size=18&duration=4000&pause=1000&color=A0A0B0&center=true&vCenter=true&width=700&lines=A+voice+agent+that+runs+your+laptop+%E2%80%94+not+just+an+assistant%2C+a+real+operator." alt="Subtitle" />

<br /><br />

<!-- Badges -->
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![Wake Word](https://img.shields.io/badge/Wake%20Word-Hey%20Buddy-8B5CF6?style=for-the-badge&logo=soundcharts&logoColor=white)
![Build](https://img.shields.io/badge/Build-Passing-22C55E?style=for-the-badge&logo=checkmarx&logoColor=white)
![Privacy](https://img.shields.io/badge/Privacy-First%20%26%20Local-6C63FF?style=for-the-badge&logo=shield&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-F59E0B?style=for-the-badge)

<br />

**[Quick Start](#-quick-start)** · **[What It Can Do](#-what-buddy-can-do)** · **[Voice Commands](#-voice-command-reference)** · **[How It Works](#-how-it-works)** · **[Architecture](#-architecture)**

</div>

---

<br />

## ⚡ What Is Buddy Agent?

> *"Hey Buddy, open Chrome and search YouTube."*

That's it. That's the whole idea.

**Buddy Agent** is a voice-activated Windows laptop operator. It understands natural English, works out what you mean, and carries out the action — opening apps, controlling browser tabs, searching the web, opening common folders, and chaining several steps into one spoken command. After the wake word it stays in an active listening session for **60 seconds**, so you can fire off follow-up commands without saying "Hey Buddy" every time.

<br />

---

## ✨ What Buddy Can Do

<br />

<div align="center">

| 🎯 Capability | 💬 Example |
|:---|:---|
| **Launch any app** | *"Open Discord"*, *"Start VS Code"*, *"Launch Spotify"* |
| **Close any app** | *"Close Chrome"*, *"Quit Notepad"* |
| **Browser tabs** | *"Open a new tab and search YouTube"*, *"Close this tab"* |
| **Web search** | *"Search for Python tutorials"*, *"Google the weather"* |
| **Navigate anywhere** | *"Go to github.com"*, *"Open YouTube"*, *"Visit Reddit"* |
| **Browser controls** | *"Go back"*, *"Refresh the page"*, *"Open incognito"* |
| **Open folders** | *"Open my Downloads"*, *"Show my Desktop folder"* |
| **Search files** | *"Find a file called resume"*, *"Search for budget"* |
| **Chain commands** | *"Open Chrome and search YouTube"* all in one breath |
| **Context awareness** | *"Close it"* → closes what you just opened |

</div>

<br />

---

## 🔐 Built With Safety First

Buddy Agent is **permission-locked by design**. The dispatcher in `buddy_assistant.py` only wires up three capability domains — everything else simply doesn't exist in the code:

```
✅  Open and close applications
✅  Control your browser  (tabs, search, navigate, bookmarks, zoom, scroll)
✅  Open common folders   (Desktop, Downloads, Documents, Pictures, Music, Videos, Home)
✅  Read-only file search by name inside those folders (max 2 levels deep, top 10 matches)
```

That's the full list. There is no keyboard snooping, no arbitrary command execution, no file deletion or modification, no screenshots, no shutdown, no volume or brightness control — **nothing else**. Anything outside this boundary gets a polite "that's outside my wheelhouse" instead of being attempted.

Extra guardrails in the app controller:

- A **critical-process blacklist** (`explorer`, `dwm`, `lsass`, `svchost`, …) can never be closed, even if you ask.
- The closer tries a gentle close first, then a forced close, then a window-title match.
- Folder access is a strict **whitelist** — arbitrary paths are refused.

<br />

---

## 🚀 Quick Start

### Prerequisites

- **OS**: Windows 10 or 11 (64-bit)
- **Python**: 3.10 or higher
- **Microphone**: Any working mic — Buddy auto-detects the best input device, no manual index needed
- **Internet**: Required for speech recognition (Google STT). Everything else — parsing, control, speech output — runs locally.

<br />

### 1 · Clone the repo

```bash
git clone https://github.com/swarajshelke12/BuddyAssistant-.git
cd BuddyAssistant-
```

### 2 · Create a virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3 · Install dependencies

```bash
pip install SpeechRecognition pyttsx3 pyaudio pyautogui pyperclip psutil pywin32
```

Exact versions are pinned in [`config.json`](#-project-structure):

| Package | Version | Purpose |
|:---|:---|:---|
| `speechrecognition` | ≥ 3.17.0 | Microphone capture + Google STT |
| `pyttsx3` | ≥ 2.99 | Offline text-to-speech (SAPI5) |
| `pyaudio` | ≥ 0.2.14 | Audio stream input |
| `pyautogui` | ≥ 0.9.54 | Keyboard shortcuts for browser control |
| `pyperclip` | ≥ 1.8.2 | Clipboard-based text pasting (handles Unicode) |
| `psutil` | ≥ 5.9.0 | Process detection and management |
| `pywin32` | ≥ 306 | Windows registry access for app indexing |

> Optional: `pygetwindow` enables bringing a running app window to the foreground (`switch_to_app` in `app_control.py`). Buddy works fine without it — it falls back to opening the app.

<br />

### 4 · Run it

```bash
# Option A — Python directly
python buddy_assistant.py

# Option B — Double-click the one-click launcher (auto-detects .venv / venv)
run_buddy.bat

# Option C — Offline NLP parser tests (no microphone needed)
python buddy_assistant.py --test
```

<br />

Once it starts, you'll see the activation banner. Then:

```
Say → "Hey Buddy"   (alternates also accepted: "Hey Hermes", "Hey Jarvis")
Wait → "Yes?" / "I'm here!" / "What's up?"
Say → your command        ← wake word + command in one breath works too
```

You then have a **60-second session window** for follow-up commands before Buddy returns to standby. Say *"Goodbye"* to end it early.

<br />

---

## 🗣️ Voice Command Reference

> Wake Buddy first: **"Hey Buddy"** *(alternates: "Hey Hermes", "Hey Jarvis")* — or include the command in the same breath: *"Hey Buddy, open Chrome"*.

<br />

### 📱 Apps

```
"Open Chrome"
"Launch Spotify"
"Start VS Code"
"Close Discord"
"Quit Notepad"
"Close it"              ← closes whatever you last opened
"Open it again"         ← reopens whatever you last opened
"Open YouTube"          ← website shortcuts open in your default browser
"Open file folder"      ← understood as File Explorer
```

Buddy finds apps by fuzzy-matching against a live index built from the Windows registry, Start Menu shortcuts, and a filesystem scan (cached for 3 days in `%LOCALAPPDATA%\BuddyAgent\app_index.json`, so repeat startups are near-instant). Common apps and sites — Chrome, Discord, Spotify, VS Code, YouTube, GitHub, Gmail and more — are built-in shortcuts.

<br />

### 🌐 Browser

Works in Chrome, Edge, and Firefox via standard keyboard shortcuts.

```
"Open a new tab"
"Open a new tab and search YouTube"
"Search for Python tutorials"
"Go to github.com"
"Close this tab"
"Next tab" / "Previous tab"
"Go back" / "Go forward"
"Refresh the page"
"Open incognito"
"Bookmark this page"
"Zoom in" / "Zoom out"
"Scroll down" / "Scroll up"
"Find <text> on this page"
"Open browser history"
"Open browser downloads"
```

<br />

### 📁 Folders

```
"Open my Downloads"
"Open my Documents"
"Open the Desktop folder"
"Show my Pictures"
"Open my Music"
"Open Videos"
"Open my Home folder"     ← your user profile folder
```

<br />

### 🔍 File Search

Read-only. Searches your common folders up to 2 levels deep and reports the top 10 matches.

```
"Search for resume"
"Find a file called budget"
"Look for presentation"
"Do I have a file called notes?"
```

<br />

### 💬 Conversation

```
"Hello"  /  "Hey"  /  "Hi"        ← Buddy greets you back
"Goodbye"  /  "Bye"  /  "Stop"    ← ends the session (Buddy says goodbye and exits)
```

<br />

### 🔗 Chained Commands *(the cool part)*

```
"Open Chrome and search YouTube"
"Close Spotify and open VLC"
"Open a new tab and go to reddit.com"
"Can you please open Discord"          ← polite words stripped automatically
"I want to launch Spotify"             ← natural phrasing understood
"Open file folder and open downloads folder and also open comet and open a new tab and search for youtube"
                                        ← all five actions run in sequence, each with spoken feedback
```

<br />

---

## ⚙️ How It Works

<br />

```
You speak
    ↓
Wake word detection  ("Hey Buddy" / "Hey Hermes" / "Hey Jarvis")
    ↓
Google Speech-to-Text (en-IN → en fallback)
    ↓
NLP Engine  (regex intent matching, compound command splitting, context resolution)
    ↓
Dispatcher  (routes to the right module — only 3 domains exist)
    ↓
         ┌──────────────┬─────────────────┬─────────────────┐
         ▼              ▼                 ▼                 ▼
    App Control    Browser Control   File Control     Denied ✗
    (open/close)   (tabs, search,    (folders only,
                    navigate)         read-only)
         └──────────────┴─────────────────┘
                        ↓
              humanize()  ← converts technical output to natural speech
                        ↓
              Buddy speaks back to you
```

<br />

The NLP engine uses **priority-ordered regex intent matching** — not a heavy LLM, not a paid cloud API. Everything runs fast and reliably on your machine:

- **Polite words**: *"could you please"*, *"I want to"*, *"can you"* → stripped before parsing
- **Compound commands**: *"open Chrome and search YouTube"* → split on `and` / `then` / `also` / `after that` into separate commands
- **Contextual references**: *"close it"* → resolved to whatever you last opened
- **Fuzzy app matching**: registry + Start Menu shortcuts + filesystem scan + PATH fallback
- **Humanized replies**: every action gets a varied, natural spoken response (*"Launching Spotify right now."*, *"Here's a fresh tab for you."*)

<br />

---

## 🏗️ Architecture

```mermaid
flowchart TD
    A[🎙️ Microphone] --> B{Wake Word\nDetected?}
    B -- No --> A
    B -- Yes --> C[🔊 Buddy responds\n'Yes?' / 'I'm here!']
    C --> D[Active Listening\n60s session window]
    D --> E[🧠 NLP Engine\nIntent Matching + Compound Split]

    E --> F{Intent Type}

    F -->|open_app / close_app| G[App Control\nRegistry + Start Menu + Fuzzy Index]
    F -->|browser_*| H[Browser Control\nKeyboard Shortcuts]
    F -->|file_open| I[File Control\nWhitelisted Folders Only]
    F -->|file_search| I
    F -->|unknown| J[🚫 Permission Denied\nPolite refusal]

    G --> K[humanize\nNatural language response]
    H --> K
    I --> K
    J --> K

    K --> L[🔊 pyttsx3 TTS\nBuddy speaks back]
    L --> D
```

<br />

---

## 📦 Project Structure

```
BuddyAgent/
│
├── buddy_assistant.py     ← Main assistant: wake word, session loop, dispatcher, personality
│
├── modules/
│   ├── __init__.py
│   ├── nlp_engine.py      ← Intent parser (regex-based, zero-LLM) + built-in test suite
│   ├── app_control.py     ← Open/close apps, fuzzy index builder, process safety blacklist
│   ├── browser_control.py ← Tab management, web search, navigation, zoom, scroll, bookmarks
│   └── file_control.py    ← Whitelisted folder access & safe read-only file search
│
├── run_buddy.bat          ← One-click Windows launcher (auto-detects .venv / venv)
├── config.json            ← App metadata, pinned requirements, supported apps & sites (v1.2.1)
└── README.md              ← You are here
```

> [!NOTE]
> **Project Origin**: Early automation experiments for this project were bootstrapped inside the Hermes agent environment. The project is now unified, standalone, and officially named **Buddy Agent** (wake word: *"Hey Buddy"*). `"Hey Hermes"` and `"Hey Jarvis"` still work as alternate wake words for continuity.

<br />

---

## ⚡ Performance & Reliability

- **60-second session window** — after the wake word, follow-up commands are picked up immediately; each successful command resets the timer
- **2-second listen timeout** in standby — Buddy stays responsive without burning CPU
- **Automatic microphone detection** — prefers physical mics, skips output devices, falls back to the system default
- **Cached app index** — first run builds the full index; afterwards it loads from disk in under 0.2s (valid for 3 days)
- **Natural phrase normalization** — understands *"file folder"* as *File Explorer*, *"my downloads folder"* as *Downloads*, and similar colloquial variations
- **Robust compound command parsing** — handles chained "and", "also", "then", "after that" across long multi-step utterances
- **Regression-tested NLP** — 23 parser tests via `python buddy_assistant.py --test`, no microphone required
- **Verified multi-command execution** — "open file folder and open downloads folder and also open comet and open a new tab and search for youtube" runs all 5 actions in sequence, each with spoken feedback

<br />

---

## 🎨 Why "Buddy Agent"?

In everyday life, nobody wants a cold, robotic assistant that forces you to memorize strict technical syntax or risks running arbitrary scripts on your machine. You want a **Buddy** — a reliable companion sitting right next to you on your desktop.

When you're busy writing code, editing video, cooking with messy hands, or relaxing on your chair, you don't want to reach for the mouse to close twenty tabs or search YouTube. You just say **"Hey Buddy"**, speak what you need, and it happens.

- **Fast & Responsive**: Operates directly at the OS and browser levels in milliseconds.
- **Privacy & Safety First**: Locked down so it can never touch your private files, delete data, or execute unsafe commands.
- **Natural Interaction**: Understands conversational English and answers back naturally.
- **Reliable by design**: Automatic microphone setup, quick session handling, and tested command parsing so it works the first time, every time.

<br />

---

## 👤 Author

<div align="center">

**Swaraj Shelke**  
*Builder of things that should exist*

[![GitHub](https://img.shields.io/badge/GitHub-swarajshelke12-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/swarajshelke12)

<br />

*Built with iterative voice testing, debugging, and a lot of "Hey Buddy, open Chrome".*

</div>

<br />

---

## 📄 License

MIT — do whatever you want, just don't blame me if Buddy develops opinions.

---

<div align="center">

<br />

*If it made your laptop feel a little more like a spaceship, it worked.*

<br />

![Footer](https://capsule-render.vercel.app/api?type=waving&color=6C63FF&height=100&section=footer)

</div>
