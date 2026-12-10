"""
CodeAlpha Internship - Advanced Chatbot Engine
A rule-based chatbot with:
  - regex intent matching
  - fuzzy matching (typo tolerance)
  - context memory (remembers your name)
  - safe arithmetic evaluation (no eval)
  - time / date answers
  - simple sentiment awareness
  - conversation history (for saving logs)
"""

import ast
import operator
import random
import re
from datetime import datetime
from difflib import get_close_matches


# ---------------------------------------------------------------- safe math
_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _eval_node(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        left, right = _eval_node(node.left), _eval_node(node.right)
        if type(node.op) is ast.Pow and abs(right) > 100:
            raise ValueError("exponent too large")
        return _BIN_OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_node(node.operand))
    raise ValueError("unsupported expression")


def safe_eval(expression: str):
    """Evaluate a pure arithmetic expression without using eval()."""
    return _eval_node(ast.parse(expression, mode="eval").body)


# ---------------------------------------------------------------- constants
JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs! 🐛",
    "Why did the Python developer go broke? He used up all his cache. 💸",
    "I told my computer I needed a break... now it won't stop sending me KitKat ads. 🍫",
]

FACTS = [
    "Python is named after Monty Python, not the snake. 🐍",
    "The first computer bug was an actual moth taped to a logbook in 1947. 🦋",
    "There are more possible chess games than atoms in the observable universe. ♟️",
]

QUOTES = [
    "\"Talk is cheap. Show me the code.\" — Linus Torvalds",
    "\"Programs must be written for people to read.\" — Harold Abelson",
    "\"Simplicity is the soul of efficiency.\" — Austin Freeman",
]

# Regex-based intents: (pattern, list of possible replies)
INTENTS = [
    (r"^(hi|hello|hey|hola|hiya|yo|sup|good (morning|afternoon|evening))\b", [
        "Hi! 👋 How can I help you today?",
        "Hello there! What's on your mind?",
        "Hey! Great to see you. Ask me anything!",
    ]),
    (r"^(how are you|how are you doing|how's it going|how is it going|how do you feel|what's up|wassup)\b", [
        "I'm doing great, thanks for asking! How about you? 🙂",
        "Running at 100% efficiency! How are you doing?",
        "All systems go. 🚀 How are you?",
    ]),
    (r"^(what is your name|what's your name|your name)\b", [
        "I'm CodeBot 🤖 — your Python-powered rule-based assistant, built for the CodeAlpha internship.",
    ]),
    (r"^(who are you)\b", [
        "I'm CodeBot — a chatbot made of rules, regex and Python. No neural networks here, just clean logic! 🤖",
    ]),
    (r"^(who (made|created|built|developed) you|who is your (creator|developer|maker))\b", [
        "I was built as part of the CodeAlpha Python Internship using pure Python + Tkinter.",
    ]),
    (r"^are you (a )?(human|real|person|robot|bot|ai)\b", [
        "I'm a bot — 100% Python, 0% biology. 🤖",
    ]),
    (r"^(thanks|thank you|thx|ty|cheers)\b", [
        "You're welcome! 😊",
        "Anytime! Happy to help.",
    ]),
    (r"^(help|what can you do|what are your (features|commands)|commands|menu)\b", [
        "Here's what I can do:\n"
        "• 💬 Small talk — greetings & feelings\n"
        "• 🧮 Math — try '12 * (3 + 4)' or 'what is 2^10'\n"
        "• 🕒 Time & date — 'what time is it?'\n"
        "• 😄 Jokes, fun facts & quotes\n"
        "• 🧠 Memory — say 'my name is ...' and I'll remember\n"
        "• 👋 Say 'bye' to exit",
    ]),
    (r"(joke|make me laugh|something funny)", [
        random.choice(JOKES),
    ]),
    (r"(fun fact|tell me something interesting|interesting fact|random fact)", [
        random.choice(FACTS),
    ]),
    (r"(quote|motivate me|inspire me|motivation)", [
        random.choice(QUOTES),
    ]),
    (r"(weather|temperature|forecast)", [
        "I have no internet access, so I can't fetch live weather. 🌦️ "
        "A rule-based bot only knows what it's been programmed with!",
    ]),
    (r"(meaning of life|purpose of life)", [
        "42. Obviously. 🌌",
    ]),
    (r"(i love you|you are (great|awesome|cool|amazing|smart|the best))", [
        "Aww, thank you! 😊 You're pretty awesome yourself.",
        "That made my circuits warm. 💙",
    ]),
    (r"(how old are you|what is your age|your age)", [
        "I was 'born' the moment this script started running — so, seconds old. 😄",
    ]),
    (r"(do you (know|like) python|what is python)", [
        "Python is my native language! 🐍 Simple syntax, powerful libraries — what's not to love?",
    ]),
]

# Fuzzy fallback map — catches typos like "helo" → "hello"
FUZZY_PHRASES = {
    "hello": "Hi! 👋 How can I help you today?",
    "how are you": "I'm doing great, thanks! How about you? 🙂",
    "what is your name": "I'm CodeBot 🤖 — your Python-powered assistant.",
    "tell me a joke": random.choice(JOKES),
    "thank you": "You're welcome! 😊",
    "help": "Type 'help' to see all my abilities — or just ask me anything!",
    "bye": "Goodbye! 👋",
}

NEGATIVE_WORDS = {"sad", "upset", "angry", "tired", "lonely", "depressed",
                  "unhappy", "stressed", "anxious", "bored", "sick", "awful"}
POSITIVE_WORDS = {"happy", "excited", "glad", "wonderful", "awesome",
                  "amazing", "fantastic", "great", "good", "excellent"}

FALLBACKS = [
    "I'm not sure I understand. 🤔 Type 'help' to see what I can do.",
    "Hmm, that's beyond my rule book! 😅 Try 'help' for ideas.",
    "I don't have an answer for that yet — but I can do math, tell jokes, and more. Type 'help'!",
]


class AdvancedChatbot:
    """Stateful rule-based chatbot with memory and history."""

    EXIT_WORDS = {"bye", "goodbye", "exit", "quit", "see you", "see ya"}

    NAME_RE = re.compile(
        r"\b(?:my name is|call me|i am called|i'm called)\s+([A-Za-z]{2,20})\b", re.I
    )
    MATH_RE = re.compile(r"(-?\d+(?:\.\d+)?(?:\s*[-+*/%^]\s*-?\d+(?:\.\d+)?)+)")

    def __init__(self):
        self.user_name = None
        self.history = []          # list of (sender, message) for chat logs

    # ------------------------------------------------------------ public API
    def respond(self, user_text: str) -> str:
        raw = user_text.strip()
        if not raw:
            return "Please type something so I can reply 🙂"

        low = raw.lower()
        reply = self._generate(raw, low)
        self.history.append(("user", raw))
        self.history.append(("bot", reply))
        return reply

    # ------------------------------------------------------------ internals
    def _generate(self, raw, low):
        core = low.strip(" ?!.,")

        # 1. goodbye
        if core in self.EXIT_WORDS:
            name = f", {self.user_name}" if self.user_name else ""
            return f"Goodbye{name}! It was nice talking to you. 👋"

        # 2. name capture ("my name is Alex")
        match = self.NAME_RE.search(raw)
        if match:
            self.user_name = match.group(1).capitalize()
            return (f"Nice to meet you, {self.user_name}! 😊 "
                    "I'll remember your name during this chat.")

        # 3. name recall
        if re.search(r"(what('s| is) my name|do you (know|remember) my name)", low):
            if self.user_name:
                return f"Your name is {self.user_name}. 🧠"
            return "You haven't told me your name yet. Try: 'my name is ...'"

        # 4. math
        math_match = self.MATH_RE.search(low)
        if math_match:
            display = math_match.group(1)
            expr = display.replace("^", "**")
            try:
                value = safe_eval(expr)
                return f"{display} = {value:g}"
            except ZeroDivisionError:
                return "You can't divide by zero! 🚫"
            except Exception:
                return "Hmm, I couldn't evaluate that expression. 🤔"

        # 5. time & date
        if re.search(r"\b(what time|current time|time is it|time now)\b", low):
            return f"The current time is {datetime.now():%I:%M %p}. 🕒"
        if re.search(r"\b(what('s| is) the date|today'?s date|what day is it|what is today)\b", low):
            return f"Today is {datetime.now():%A, %d %B %Y}. 📅"

        # 6. sentiment / mood
        mood = re.search(r"\b(?:i am|i'm|im|i feel|feeling)\b(.*)", low)
        if mood:
            tail = mood.group(1)
            if any(re.search(rf"\b{w}\b", tail) for w in NEGATIVE_WORDS):
                return random.choice([
                    "I'm sorry to hear that. 💙 Take a deep breath — things can get better. Want to tell me more?",
                    "That sounds tough. I'm here if you want to talk about it. 🙂",
                ])
            if any(re.search(rf"\b{w}\b", tail) for w in POSITIVE_WORDS):
                return random.choice([
                    "That's wonderful to hear! 😄",
                    "Love that energy — keep it up! 🚀",
                ])

        # 7. regex intents
        for pattern, replies in INTENTS:
            if re.search(pattern, core):
                return random.choice(replies)

        # 8. fuzzy typo matching
        close = get_close_matches(core, list(FUZZY_PHRASES.keys()), n=1, cutoff=0.72)
        if close:
            return FUZZY_PHRASES[close[0]]

        # 9. fallback
        return random.choice(FALLBACKS)