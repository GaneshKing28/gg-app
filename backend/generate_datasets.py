"""
GG - Dataset Generator
Generates synthetic training datasets for:
1. Tone/mood detection
2. Task categorisation
3. Signal extraction

Run: python generate_datasets.py
Output: /datasets/ folder with JSON files
"""

import json
import random
import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "../datasets")
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ─── Dataset 1: Tone Detection ────────────────────────────────────────────────

TONE_EXAMPLES = {
    "stressed": [
        "I have so much due tomorrow and I don't know where to start",
        "Everything is piling up and I feel like I can't breathe",
        "I'm really struggling with all this work pressure",
        "There's too much happening at once, I'm stressed out",
        "My deadlines are all clashing and I'm panicking",
        "I feel like I'm failing at everything right now",
        "The pressure is getting to me, I don't know what to do first",
        "I've got 5 assignments and a presentation all due this week",
        "I haven't slept properly because of everything I need to do",
        "Work and uni at the same time is killing me",
    ],
    "overwhelmed": [
        "I genuinely don't know where to begin, there's just too much",
        "I'm drowning in tasks and nothing is getting done",
        "I've got loads on my plate and I feel paralysed",
        "Everything needs to happen at once and I can't cope",
        "I feel so overwhelmed I can't even make a list",
        "There are too many things I need to do and I don't know which matters",
        "I'm completely lost with how much I have to handle",
        "My to-do list never ends and it's making me freeze up",
        "I have too many responsibilities and not enough hours",
        "I feel stuck because everything feels urgent",
    ],
    "rushed": [
        "I only have 2 hours before my deadline",
        "Quick, what should I do first? I have no time",
        "I need to get through this fast",
        "Running out of time, need to prioritise NOW",
        "I've got 30 minutes before I need to leave",
        "Tell me quickly what the most important thing is",
        "Short on time, what's the move?",
        "I'm in a rush, just give me the key things",
        "No time to waste, help me focus",
        "My meeting starts in an hour and I haven't prepared",
    ],
    "tired": [
        "I'm exhausted but I still have things to do",
        "I'm so drained I can barely think",
        "Haven't slept well and everything feels hard today",
        "I'm running on empty but I need to keep going",
        "I feel burnt out and unmotivated",
        "Too tired to even start anything",
        "I need to do stuff but I'm completely wiped",
        "I slept badly and now I can't focus",
        "Everything is taking twice as long because I'm so tired",
        "I'm tired of being tired but the work doesn't stop",
    ],
    "motivated": [
        "I'm ready to crush it today, let's go!",
        "Feeling really good and want to make the most of today",
        "I'm pumped and want to smash my goals",
        "Today feels like a productive day, let's plan it out",
        "I'm in a great headspace and want to get loads done",
        "Feeling motivated and want to make progress on my goals",
        "Let's do this! I've got energy and focus today",
        "I want to have the most productive day possible",
        "I feel great and ready to tackle everything on my list",
        "Good vibes today, help me channel this into something useful",
    ],
    "neutral": [
        "What should I do today?",
        "Help me plan my week",
        "I have some tasks I need to sort out",
        "Can you help me organise my day?",
        "I need to get a few things done today",
        "What's the best way to approach my tasks?",
        "Help me figure out my priorities",
        "I want to be productive today",
        "Can you help me make a plan?",
        "I've got things to do, not sure where to start",
    ],
}

def generate_tone_dataset():
    dataset = []
    for tone, examples in TONE_EXAMPLES.items():
        for text in examples:
            dataset.append({
                "input": text,
                "label": tone,
                "task": "tone_classification"
            })

    # Shuffle for training
    random.shuffle(dataset)

    path = os.path.join(OUTPUT_DIR, "tone_detection_dataset.json")
    with open(path, "w") as f:
        json.dump(dataset, f, indent=2)
    print(f"✅ Tone dataset: {len(dataset)} examples → {path}")
    return dataset


# ─── Dataset 2: Task Categorisation ──────────────────────────────────────────

TASK_CATEGORY_EXAMPLES = {
    "Academic": [
        "I need to finish my dissertation chapter",
        "Submit the coursework by Friday",
        "Study for my maths exam",
        "Write a 2000 word essay on climate change",
        "Complete my lab report",
        "Prepare for my seminar presentation",
        "Read 3 research papers for literature review",
        "Do my computer science assignment",
        "Revise for my physics test",
        "Submit the group project report",
    ],
    "Work": [
        "Send the quarterly report to my manager",
        "Prepare slides for the client meeting",
        "Reply to all my work emails",
        "Finish the code review before standup",
        "Update the project timeline",
        "Call the client about the contract",
        "Complete my performance review form",
        "Fix the bug before deployment",
        "Attend the team retrospective",
        "Create the onboarding document for new hires",
    ],
    "Personal": [
        "Clean my flat",
        "Call my mum",
        "Book a dentist appointment",
        "Sort out my wardrobe",
        "Plan my weekend trip",
        "Respond to personal messages",
        "Cook a proper meal this week",
        "Catch up with a friend",
        "Sort out my room",
        "Renew my passport",
    ],
    "Health": [
        "Go for a 30 minute run",
        "Drink 2 litres of water today",
        "Sleep by 11pm",
        "Do my physiotherapy exercises",
        "Take my medication",
        "Book a GP appointment",
        "Meditate for 10 minutes",
        "Go to the gym",
        "Meal prep healthy food for the week",
        "Get a full night's sleep",
    ],
    "Finance": [
        "Pay my rent this week",
        "Check my bank statement",
        "Set a budget for the month",
        "Transfer money to savings",
        "Cancel subscriptions I don't use",
        "File my tax return",
        "Check if I was charged correctly",
        "Look into student finance options",
        "Track my spending this week",
        "Pay back money I owe a friend",
    ],
}

def generate_task_category_dataset():
    dataset = []
    for category, examples in TASK_CATEGORY_EXAMPLES.items():
        for text in examples:
            dataset.append({
                "input": text,
                "label": category,
                "task": "task_categorisation"
            })
    random.shuffle(dataset)
    path = os.path.join(OUTPUT_DIR, "task_category_dataset.json")
    with open(path, "w") as f:
        json.dump(dataset, f, indent=2)
    print(f"✅ Task category dataset: {len(dataset)} examples → {path}")
    return dataset


# ─── Dataset 3: GG Conversation Pairs ────────────────────────────────────────

CONVERSATION_PAIRS = [
    {
        "user": "I have 3 assignments due tomorrow and I spent too much on food today and only have 2 hours",
        "tone": "overwhelmed",
        "gg_response": "That's a lot to carry at once — let's not panic. With 2 hours, pick the assignment that loses you the most marks if it's late. Spending can be sorted tomorrow. You've got this 💪"
    },
    {
        "user": "I'm so tired but I need to finish this essay",
        "tone": "tired",
        "gg_response": "Take a 10-minute break, drink some water, then set a timer for 25 minutes of focused writing. Small chunks — you don't have to do it all at once 🙏"
    },
    {
        "user": "Let's go! I'm feeling great today, want to get loads done",
        "tone": "motivated",
        "gg_response": "Love this energy! Let's make it count 🚀 What are your top 3 things today — let's hit those first while you're flying."
    },
    {
        "user": "I have a meeting in an hour and I haven't prepared at all",
        "tone": "rushed",
        "gg_response": "Quick wins: skim the agenda, note 2 things you want to say, and show up confident. One hour is enough to not go in blank. Go!"
    },
    {
        "user": "Everything is piling up and I feel paralysed",
        "tone": "overwhelmed",
        "gg_response": "I hear you — that feeling is real. Let's just pick ONE thing to do in the next 20 minutes. That's it. Just one. What's the smallest thing on your list? 🤝"
    },
]

def generate_conversation_dataset():
    path = os.path.join(OUTPUT_DIR, "gg_conversation_dataset.json")
    with open(path, "w") as f:
        json.dump(CONVERSATION_PAIRS, f, indent=2)
    print(f"✅ Conversation dataset: {len(CONVERSATION_PAIRS)} pairs → {path}")
    return CONVERSATION_PAIRS


# ─── Run all generators ───────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n🔧 GG Dataset Generator\n" + "="*40)
    tone_data     = generate_tone_dataset()
    category_data = generate_task_category_dataset()
    conv_data     = generate_conversation_dataset()
    print(f"\n✅ All datasets generated in /datasets/")
    print(f"   Total training examples: {len(tone_data) + len(category_data) + len(conv_data)}")
