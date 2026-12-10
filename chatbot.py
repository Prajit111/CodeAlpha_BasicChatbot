"""
CodeAlpha Internship - Task 4: Basic Chatbot
Concepts: if-elif, functions, loops, input/output
"""

import random

# Exit commands
EXIT_COMMANDS = {"bye", "exit", "quit", "goodbye"}


def get_response(user_input):
    """Return a reply based on simple rule-based matching."""
    message = user_input.lower().strip()

    if message in ("hello", "hi", "hey", "hola"):
        return random.choice(["Hi!", "Hello there!", "Hey! How can I help you?"])

    elif message in ("how are you", "how are you?", "how's it going"):
        return "I'm fine, thanks! How about you?"

    elif message in ("i am fine", "i'm fine", "good", "great", "i am good"):
        return "Glad to hear that! 😊"

    elif message in ("what is your name", "what's your name", "your name"):
        return "I'm CodeBot, a simple rule-based chatbot built in Python."

    elif message in ("who created you", "who made you"):
        return "I was created as part of the CodeAlpha Python Internship."

    elif message in ("help", "what can you do"):
        return ("I can chat about simple things. Try saying: "
                "'hello', 'how are you', 'what is your name', 'tell me a joke', or 'bye'.")

    elif message in ("tell me a joke", "joke"):
        return random.choice([
            "Why do programmers prefer dark mode? Because light attracts bugs! 🐛",
            "Why did the Python developer go broke? Because he used up all his cache. 💸",
            "I told my computer I needed a break... now it won't stop sending me KitKat ads."
        ])

    elif message in ("thanks", "thank you"):
        return "You're welcome! 😊"

    elif message in EXIT_COMMANDS:
        return "Goodbye! It was nice talking to you. 👋"

    else:
        return "Sorry, I didn't understand that. Type 'help' to see what I can do."


def chat():
    """Run the chatbot loop until the user says bye."""
    print("=" * 45)
    print("        🤖 CodeBot — Simple Chatbot")
    print("=" * 45)
    print("Type 'bye' to end the conversation.\n")

    while True:
        user_input = input("You: ").strip()

        # Handle empty input
        if not user_input:
            print("Bot: Please type something!\n")
            continue

        reply = get_response(user_input)
        print(f"Bot: {reply}\n")

        # Exit after replying to a goodbye
        if user_input.lower() in EXIT_COMMANDS:
            break


if __name__ == "__main__":
    chat()