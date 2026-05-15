# The goal of the game is that if your budget is more than what you get on the machine,
# you win thr differance (budget+number on machine)
import random
budget = input("Enter your budget: ")

while not budget.isdigit():
    print("That's not a valid number. Please try again.")
    budget = input("Enter your budget: ")

budget = int(budget)

options = {
    "apple": 150,
    "banana": 120,
    "lemon": 85,
    "orange": 130,
    "watermelon": 4500,
    "strawberry": 12,
    "blueberry": 2,
    "pineapple": 1200,
    "grape": 5,
    "peach": 150,
    "mango": 200,
    "kiwi": 75,
    "cherry": 8,
    "avocado": 160,
    "plum": 65
}

fruits_dict = {
    "apple": "🍎",
    "banana": "🍌",
    "lemon": "🍋",
    "orange": "🍊",
    "watermelon": "🍉",
    "strawberry": "🍓",
    "blueberry": "🫐",
    "pineapple": "🍍",
    "grape": "🍇",
    "peach": "🍑",
    "mango": "🥭",
    "kiwi": "🥝",
    "cherry": "🍒",
    "avocado": "🥑",
    "plum": "🟣"
}

press_to_play = input("press any key to start the slot machine")

while budget > 0:

    key1, value1 = random.choice(list(options.items()))
    key2, value2 = random.choice(list(options.items()))
    key3, value3 = random.choice(list(options.items()))
    v1 = fruits_dict[key1]
    v2 = fruits_dict[key2]
    v3 = fruits_dict[key3]

    print("Result of machine: ")
    print(" ┌─────────────┐")
    print(f"\t {v1} {v2} {v3} ")
    print(" └─────────────┘")

    differance = value1+value2+value3

    if key1 == key2 == key3:
        # Huge reward: Win 10x the fruit's value + budget difference
        winnings = (value1 * 10) + (budget - differance)
        print(f"🎉 JACKPOT! Triple {key1}! You won ${winnings}!")
        budget += winnings
    else:
        budget = budget - (0.05 * budget)
        print(f"You lost: ${(0.05 * budget)} from your budget")
        print(f"Current budget: ${budget}")

    y_or_n = input("Would you like to play with the rest of your budget? "
                   "(y/press anything to stop and get back the rest of your budget)")
    if y_or_n == "y":
        continue
    else:
        break
