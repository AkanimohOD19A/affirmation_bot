import random

affirmations = [
    "I’m so proud of you.",
    "You are doing an amazing job.",
    "You inspire me every day.",
    "I love the way you think.",
    "You are enough just as you are.",
    "Your kindness makes the world better.",
    "I admire your persistence.",
    "I’m so thankful to have you in my life.",
    "You bring so much joy to others.",
    "I believe in you.",
    "Your laughter brightens my day.",
    "You are making a difference.",
]

def get_affirmations():
    return random.choice(affirmations)

print(get_affirmations())