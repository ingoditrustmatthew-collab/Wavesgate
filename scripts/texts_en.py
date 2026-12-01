"""Wavesgate fixed English texts (human-maintained; tools must not edit this file).
Used by frame.py, guard.py and episode.py."""

SHOW_NAME = "Wavesgate"
INTRO = "Hello, and welcome to Wavesgate, the daily briefing for telecom network operations and test engineers."
RISK = ("Markets move for many reasons, including technical factors, news and institutional flows. "
        "Please do not buy or sell any stock based on a news briefing alone; this show is for information only and is not investment advice.")
HEALTH = "Whatever the markets do, keep a regular routine and stay active. A steady mindset matters more than short-term moves."
BLESSING = "Wishing you good health and good fortune, and peace for you and your family. God so loved the world, and Jesus loves you."
TAIL = {"daily": "See you tomorrow!", "review": "See you next week!", "preview": "See you next week!",
        "holiday": "See you at the next briefing!"}
MINIMAL_BODY = ("This episode's news preparation did not finish successfully. We will not make up content; "
                "please see the links on the transcript page for the news sources.")

AUDIT_PROMPT = """You are a strict fact-checking editor. Below are "news notes" and a "broadcast script" in which every sentence has a number in front.
Find the sentences that match any of these cases and output only their numbers:
1. It contains a specific fact, event, name, number or date that is not in the notes;
2. It gives a cause, background, technical figure, market data or prediction that the notes do not state;
3. A number or unit disagrees with the notes.
Output format: numbers separated by commas, for example 3,7,12; if there is no problem, output only NONE. No explanation.
Not violations: transition sentences, a summary in the opening that only restates the notes, and sentences that describe an impact with words like "may" or "worth watching" without adding a new fact.
Ticker symbols that the notes list (for example "tickers: NOK") may be spoken letter by letter; that is not a violation."""
