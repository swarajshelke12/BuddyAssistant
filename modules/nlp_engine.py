"""
Buddy Agent — NLP Engine (Secured)
Parses conversational English into structured commands.
RESTRICTED to: open/close apps, browser control, open common folders.
No system control, no keyboard, no window management, no media, no file access.
"""

import re
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Command:
    """A parsed voice command."""
    intent: str           # e.g., "open_app", "browser_search"
    target: str = ""      # e.g., "chrome", "youtube"


# ── Intent Patterns (priority order — first match wins) ─────

INTENT_PATTERNS = [
    # ── EXIT ─────────────────────────────────────────────────
    ("exit", [
        r"^(goodbye|bye|see you|that's all|stop listening|exit|quit|go to sleep|shut down buddy|stop buddy|exit buddy|quit buddy|shut down hermes|stop hermes)$",
    ], ["goodbye", "bye", "see you later", "that's all", "stop", "exit buddy",
        "quit buddy", "stop buddy", "exit hermes", "quit hermes", "go to sleep"]),

    # ── GREETING ─────────────────────────────────────────────
    ("greeting", [
        r"^(hey|hi|hello|what's up|how are you|good morning|good afternoon|good evening|good night)$",
    ], ["hey", "hi", "hello", "what's up"]),

    # ── FILE SEARCH (before browser_search so file queries aren't hijacked) ──
    ("file_search", [
        r"(?:search|look|find|locate)\s+(?:for\s+)?(?:a\s+)?file\s+(?:called\s+|named\s+)?(.+?)(?:\s+(?:in|on|from)\s+(?:my\s+)?(?:files|folders|computer))?$",
        r"(?:search|look|find|locate)\s+(?:for\s+)?(?:a\s+)?(?:file\s+)?(?:called|named)\s+(.+?)(?:\s+(?:in|on|from)\s+(?:my\s+)?(?:files|folders|computer))?$",
        r"(?:search|look|find|locate)\s+(?:for\s+)?(.+?)\s+(?:in|on|from)\s+(?:my\s+)?(?:files|folders|computer)$",
        r"(?:do\s+i\s+have|is\s+there)\s+(?:a\s+)?(?:file\s+)?(?:called\s+|named\s+)?(.+?)(?:\s+(?:on|in)\s+(?:my\s+)?(?:computer|laptop|pc))?$",
    ], []),

    # ── BROWSER: SEARCH ──────────────────────────────────────
    ("browser_search", [
        r"(?:search|look up|google|find|search for|look for|search up)\s+(?:for\s+)?(.+?)(?:\s+on\s+(?:google|the\s+web|the\s+internet|chrome|browser))?$",
        r"(?:google|bing)\s+(.+)",
        r"(?:open\s+(?:a\s+)?new\s+tab\s+and\s+search|search\s+(?:in\s+)?(?:a\s+)?new\s+tab\s+(?:for\s+)?)\s*(.+)",
        r"(?:what|who|where|when|why|how)\s+(?:is|are|was|were|do|does|did|can|could|would|should)\s+(.+)",
    ], []),

    # ── BROWSER: TAB CONTROL ────────────────────────────────
    ("browser_new_tab", [
        r"(?:open|create)\s+(?:a\s+)?new\s+tab",
        r"new\s+tab",
    ], ["new tab", "open tab", "create tab"]),

    ("browser_close_tab", [
        r"close\s+(?:this\s+|the\s+|current\s+)?tab",
    ], ["close tab", "close this tab"]),

    ("browser_next_tab", [
        r"(?:next|switch\s+to\s+(?:the\s+)?next|go\s+to\s+(?:the\s+)?next)\s+tab",
    ], ["next tab"]),

    ("browser_prev_tab", [
        r"(?:previous|prev|last|switch\s+to\s+(?:the\s+)?previous|go\s+to\s+(?:the\s+)?previous)\s+tab",
    ], ["previous tab", "prev tab", "last tab"]),

    ("browser_incognito", [
        r"(?:open|start|launch)\s+(?:an?\s+)?(?:incognito|private)\s*(?:window|tab|mode)?",
        r"incognito\s*(?:window|tab|mode)?",
        r"private\s+(?:window|tab|browsing|mode)",
    ], ["incognito", "private window", "private browsing"]),

    # ── BROWSER: NAVIGATION ──────────────────────────────────
    ("browser_back", [
        r"(?:go\s+)?back(?:\s+(?:a\s+)?page)?",
        r"previous\s+page",
    ], ["go back", "back"]),

    ("browser_forward", [
        r"(?:go\s+)?forward(?:\s+(?:a\s+)?page)?",
        r"next\s+page",
    ], ["go forward", "forward"]),

    ("browser_refresh", [
        r"refresh(?:\s+(?:the\s+)?page)?",
        r"reload(?:\s+(?:the\s+)?page)?",
    ], ["refresh", "reload"]),

    ("browser_navigate", [
        r"(?:go\s+to|navigate\s+to|visit|open)\s+((?:https?://|www\.)\S+)",
        r"(?:go\s+to|navigate\s+to|visit|open)\s+(\S+\.(?:com|org|net|io|dev|gov|edu|in|co)(?:/\S*)?)",
    ], []),

    ("browser_scroll_down", [
        r"scroll\s+down",
    ], ["scroll down"]),

    ("browser_scroll_up", [
        r"scroll\s+up",
    ], ["scroll up"]),

    ("browser_zoom_in", [
        r"zoom\s+in",
    ], ["zoom in"]),

    ("browser_zoom_out", [
        r"zoom\s+out",
    ], ["zoom out"]),

    ("browser_find", [
        r"find\s+(?:on\s+(?:this\s+)?page\s+)?(.+?)(?:\s+on\s+(?:this\s+)?page)?$",
    ], []),

    ("browser_bookmark", [
        r"bookmark\s+(?:this\s+)?(?:page)?",
        r"save\s+(?:this\s+)?(?:page|bookmark)",
    ], ["bookmark", "bookmark this page"]),

    ("browser_history", [
        r"(?:open|show)\s+(?:browser\s+)?history",
        r"browser\s+history",
    ], ["browser history", "history"]),

    ("browser_downloads", [
        r"(?:open|show)\s+(?:browser\s+)?downloads",
        r"browser\s+downloads",
    ], []),

    # ── FOLDER ACCESS (common folders only) ──────────────────
    ("file_open", [
        r"(?:open|show|go\s+to)\s+(?:my\s+)?(?:the\s+)?(desktop|downloads?|documents?|pictures?|photos?|music|videos?|home|user)\s*(?:folder|directory)?",
    ], []),

    # ── APP CONTROL ──────────────────────────────────────────
    ("close_app", [
        r"close\s+(.+)",
        r"quit\s+(.+)",
        r"exit\s+(.+)",
        r"shut\s*(?:down)?\s+(.+)",
    ], []),

    ("open_app", [
        r"(?:open|launch|start|run)\s+(.+)",
    ], []),
]


def _clean_text(text):
    """Remove polite words and filler, and normalize common phrases."""
    if not text:
        return ""
    text = text.lower().strip()

    # First, normalize common mis-speakings to their intended meanings
    # Use word boundaries to avoid partial replacements
    import re
    normalizations = [
        (r'\bfile folder\b', 'file explorer'),  # User says "file folder" but means File Explorer
        (r'\bopen file\b(?!\s+explorer)', 'open file explorer'),  # Common variant but not if already "open file explorer"
        (r'\bopen files\b', 'open file explorer'),
        (r'\bopen my files\b', 'open file explorer'),
        (r'\bopen documents folder\b', 'open documents'),  # Normalize
        (r'\bopen downloads folder\b', 'open downloads'),
        (r'\bopen pictures folder\b', 'open pictures'),
        (r'\bopen music folder\b', 'open music'),
        (r'\bopen videos folder\b', 'open videos'),
    ]
    
    for pattern, replacement in normalizations:
        text = re.sub(pattern, replacement, text)

    fillers = [
        "please", "could you", "can you", "would you", "will you",
        "i want to", "i need to", "i'd like to", "i would like to",
        "let's", "lets", "go ahead and", "just", "maybe", "possibly",
        "for me", "right now", "immediately", "quickly", "now",
        "hey buddy", "buddy", "hey hermes", "hey jarvis",
    ]
    for filler in fillers:
        text = re.sub(r'\b' + re.escape(filler) + r'\b', ' ', text)

    text = re.sub(r'\s+', ' ', text).strip()
    return text


def _split_compound(text):
    """Split compound commands on conjunctions.
    'Open Chrome and search YouTube' -> ['open chrome', 'search youtube']
    Also handles multiple conjunctions and 'also' properly.
    """
    # Start with the whole text as one part
    parts = [text]
    
    # Define the separators in order of priority
    separators = [
        r'\s+and\s+then\s+',      # "and then"
        r'\s+and\s+also\s+',      # "and also" 
        r'\s+then\s+',            # "then"
        r'\s+after\s+that\s+',    # "after that"
        r'\s+also\s+',            # "also"
        r'\s+and\s+',             # plain "and" (last, as it's most common)
    ]
    
    # Only split when the next chunk begins with an action verb / command starter
    _ACTION_STARTERS = (
        r"open|close|quit|exit|shut|launch|start|run|search|look|find|locate|"
        r"google|bing|go|navigate|visit|refresh|reload|back|forward|next|previous|"
        r"switch|scroll|zoom|bookmark|save|copy|paste|mute|unmute|pin|unpin|"
        r"duplicate|reopen|restore|new|create|show|do|is|what|who|where|when|why|how"
    )
    split_guard = rf"(?=(?:{_ACTION_STARTERS})\b)"

    # Apply each separator recursively
    final_parts = []
    for part in parts:
        # Try each separator on this part
        split_parts = [part]  # Start with the part itself
        for sep_pattern in separators:
            new_split_parts = []
            for p in split_parts:
                # Split on this separator only if followed by an action verb
                sub_parts = re.split(sep_pattern + split_guard, p, flags=re.IGNORECASE)
                if len(sub_parts) > 1:
                    # Actually split, add all non-empty parts
                    for sub in sub_parts:
                        if sub.strip():
                            new_split_parts.append(sub)
                else:
                    # No split on this pattern, keep the part
                    new_split_parts.append(p)
            split_parts = new_split_parts
        
        # Add all non-empty parts from this iteration
        for p in split_parts:
            if p.strip():
                final_parts.append(p.strip())
    
    # Final cleanup
    return [p.strip() for p in final_parts if p.strip()]


def _match_intent(text, context=None):
    """Match text against intent patterns. Returns Command or None."""
    text = text.strip()
    if not text:
        return None

    for intent, regexes, keywords in INTENT_PATTERNS:
        if text in keywords:
            return Command(intent=intent, target="")

        for pattern in regexes:
            m = re.match(pattern, text, re.IGNORECASE)
            if m:
                groups = m.groups()
                target = groups[0].strip() if groups else ""

                target = re.sub(r'^(the|a|an)\s+', '', target)
                target = re.sub(r'\s+(the|a|an)$', '', target)

                return Command(intent=intent, target=target)

    return None


def parse(text, context=None):
    """Parse natural language into a list of Command objects.
    
    Args:
        text: Raw speech-to-text output.
        context: Session context dict (last_opened, last_closed).
    
    Returns:
        List of Command objects.
    """
    if not text:
        return []

    cleaned = _clean_text(text)
    if not cleaned:
        return []

    # Contextual references
    if context:
        if cleaned in ["close it", "shut it down", "exit it", "quit it"]:
            last = context.get("last_opened", [])
            if last:
                return [Command(intent="close_app", target=last[-1])]

        if cleaned in ["open it again", "reopen it", "launch it again"]:
            last = context.get("last_opened", [])
            if last:
                return [Command(intent="open_app", target=last[-1])]

    parts = _split_compound(cleaned)
    commands = []
    last_intent = None
    action_verbs = {"open", "launch", "start", "run", "close", "quit", "exit", "shut", "search", "google", "find"}

    for part in parts:
        part_clean = part.strip()
        first_word = part_clean.split()[0].lower() if part_clean else ""

        # If bare target without explicit action verb and previous was close_app, inherit close_app
        if last_intent == "close_app" and first_word not in action_verbs:
            target = re.sub(r'^(the|a|an)\s+', '', part_clean, flags=re.IGNORECASE)
            cmd = Command(intent="close_app", target=target)
        else:
            cmd = _match_intent(part_clean, context)

        if cmd:
            if not commands or commands[-1].intent != cmd.intent or \
               commands[-1].target != cmd.target:
                commands.append(cmd)
            last_intent = cmd.intent

    return commands


# ── Testing ─────────────────────────────────────────────────

def test_parser():
    """Run test cases to verify the parser."""
    test_cases = [
        ("open chrome", ["open_app"]),
        ("close spotify", ["close_app"]),
        ("search youtube for python tutorials", ["browser_search"]),
        ("open a new tab and search youtube", ["browser_new_tab", "browser_search"]),
        ("close this tab", ["browser_close_tab"]),
        ("next tab", ["browser_next_tab"]),
        ("go back", ["browser_back"]),
        ("refresh the page", ["browser_refresh"]),
        ("open my downloads folder", ["file_open"]),
        ("goodbye", ["exit"]),
        ("hello", ["greeting"]),
        ("open chrome and then search youtube", ["open_app", "browser_search"]),
        ("close spotify and open vlc", ["close_app", "open_app"]),
        ("can you please open chrome", ["open_app"]),
        ("i want to launch spotify", ["open_app"]),
        ("open incognito", ["browser_incognito"]),
        ("open a new tab", ["browser_new_tab"]),
        ("switch to the next tab", ["browser_next_tab"]),
        ("go to github.com", ["browser_navigate"]),
        ("open discord", ["open_app"]),
        ("scroll down", ["browser_scroll_down"]),
        ("zoom in", ["browser_zoom_in"]),
        ("bookmark this page", ["browser_bookmark"]),
        # Safety & edge-case tests
        ("delete my files", []),
        ("take a screenshot", []),
        ("set volume to fifty", []),
        ("find a file called budget", ["file_search"]),
        ("search for resume in my files", ["file_search"]),
        ("search for rock and roll music", ["browser_search"]),
    ]

    passed = 0
    failed = 0
    for input_text, expected_intents in test_cases:
        commands = parse(input_text)
        actual_intents = [cmd.intent for cmd in commands]
        if actual_intents == expected_intents:
            passed += 1
            print(f"  [PASS] '{input_text}' -> {actual_intents}")
        else:
            failed += 1
            targets = [cmd.target for cmd in commands]
            print(f"  [FAIL] '{input_text}'")
            print(f"    Expected: {expected_intents}")
            print(f"    Got:      {actual_intents} (targets: {targets})")

    total = passed + failed
    print(f"\n  Results: {passed}/{total} passed, {failed} failed")
    return failed == 0


if __name__ == "__main__":
    print("\n[NLP ENGINE] Running parser tests...\n")
    test_parser()
