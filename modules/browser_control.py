"""
Buddy Agent — Browser Control
Handles: new tab, close tab, switch tabs, search, navigate, back/forward,
         refresh, incognito, zoom, find on page, bookmarks.
Keyboard automation is used only for browser shortcuts (browser-agnostic: Comet/Chrome/Edge/Firefox).
"""

import time
import pyautogui
import pyperclip

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.05


def _hotkey(*keys, msg, delay=0):
    """Send a keyboard shortcut and return (ok, message)."""
    try:
        pyautogui.hotkey(*keys)
        if delay:
            time.sleep(delay)
        return True, msg
    except Exception as e:
        return False, f"Browser shortcut failed: {e}"


def new_tab():
    """Open a new browser tab (Ctrl+T)."""
    return _hotkey('ctrl', 't', msg="New tab opened", delay=0.3)


def close_tab():
    """Close the current browser tab (Ctrl+W)."""
    return _hotkey('ctrl', 'w', msg="Tab closed")


def next_tab():
    """Switch to the next tab (Ctrl+Tab)."""
    return _hotkey('ctrl', 'tab', msg="Switched to next tab")


def prev_tab():
    """Switch to the previous tab (Ctrl+Shift+Tab)."""
    return _hotkey('ctrl', 'shift', 'tab', msg="Switched to previous tab")


def search(query):
    """Open a new tab and search for a query."""
    if not query:
        return False, "Nothing to search for."
    try:
        pyautogui.hotkey('ctrl', 't')
        time.sleep(0.5)
        pyperclip.copy(query)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.2)
        pyautogui.press('enter')
        return True, f"Searching for {query}"
    except Exception as e:
        return False, f"Couldn't search: {e}"


def navigate(url):
    """Navigate to a URL in the current tab."""
    if not url:
        return False, "No URL to navigate to."
    if not url.startswith(("http://", "https://", "www.")):
        if "." in url:
            url = "https://" + url
        else:
            return search(url)
    if url.startswith("www."):
        url = "https://" + url
    try:
        pyautogui.hotkey('ctrl', 'l')
        time.sleep(0.3)
        pyperclip.copy(url)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.2)
        pyautogui.press('enter')
        return True, f"Navigating to {url}"
    except Exception as e:
        return False, f"Couldn't navigate: {e}"


def go_back():
    """Go back in browser history (Alt+Left)."""
    return _hotkey('alt', 'left', msg="Going back")


def go_forward():
    """Go forward in browser history (Alt+Right)."""
    return _hotkey('alt', 'right', msg="Going forward")


def refresh():
    """Refresh the current page (F5)."""
    try:
        pyautogui.press('f5')
        return True, "Page refreshed"
    except Exception as e:
        return False, f"Couldn't refresh: {e}"


def open_incognito():
    """Open an incognito/private window (Ctrl+Shift+N)."""
    return _hotkey('ctrl', 'shift', 'n', msg="Incognito window opened", delay=0.5)


def zoom_in():
    """Zoom in (Ctrl+Plus)."""
    return _hotkey('ctrl', '+', msg="Zoomed in")


def zoom_out():
    """Zoom out (Ctrl+Minus)."""
    return _hotkey('ctrl', '-', msg="Zoomed out")


def find_on_page(text=None):
    """Open find bar (Ctrl+F), optionally type search text."""
    try:
        pyautogui.hotkey('ctrl', 'f')
        if text:
            time.sleep(0.3)
            pyperclip.copy(text)
            pyautogui.hotkey('ctrl', 'v')
        return True, f"Find opened{f' — searching for {text}' if text else ''}"
    except Exception as e:
        return False, f"Couldn't open find: {e}"


def bookmark():
    """Bookmark the current page (Ctrl+D)."""
    return _hotkey('ctrl', 'd', msg="Page bookmarked")


def open_downloads():
    """Open the downloads page (Ctrl+J)."""
    return _hotkey('ctrl', 'j', msg="Downloads opened")


def open_history():
    """Open browser history (Ctrl+H)."""
    return _hotkey('ctrl', 'h', msg="History opened")


def scroll_down(amount=5):
    """Scroll down the page."""
    try:
        pyautogui.scroll(-amount)
        return True, "Scrolled down"
    except Exception as e:
        return False, f"Couldn't scroll: {e}"


def scroll_up(amount=5):
    """Scroll up the page."""
    try:
        pyautogui.scroll(amount)
        return True, "Scrolled up"
    except Exception as e:
        return False, f"Couldn't scroll: {e}"
