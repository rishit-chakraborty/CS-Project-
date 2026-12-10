
import random

WORDS = [
    "PYTHON", "COMPUTER", "DATABASE", "PROGRAM", "VARIABLE",
    "FUNCTION", "KEYBOARD", "NETWORK", "SOFTWARE", "INTERNET",
    "ALGORITHM", "CODING", "PRINTER", "BINARY", "MEMORY",
]

LEVELS = {
    1: {"name": "Easy", "size": 8, "word_count": 3,
        "directions": [(0, 1)]},
    2: {"name": "Medium", "size": 10, "word_count": 4,
        "directions": [(0, 1), (1, 0)]},
    3: {"name": "Hard", "size": 12, "word_count": 5,
        "directions": [(0, 1), (1, 0), (1, 1)]},
}

HIGH_SCORE_FILE = "high_scores.txt"

def create_grid(size):
    return [[random.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(size)]
            for _ in range(size)]

def get_word_cells(row, col, dr, dc, word):
    return [(row + index * dr, col + index * dc)
            for index in range(len(word))]

def place_one_word(grid, word, directions, occupied):
    size = len(grid)
    for _ in range(500):
        dr, dc = random.choice(directions)
        row = random.randrange(size)
        col = random.randrange(size)
        cells = get_word_cells(row, col, dr, dc, word)
        in_bounds = all(0 <= r < size and 0 <= c < size for r, c in cells)
        is_free = all((r, c) not in occupied for r, c in cells)
        if in_bounds and is_free:
            for (r, c), letter in zip(cells, word):
                grid[r][c] = letter
                occupied.add((r, c))
            return True
    return False

def place_words(grid, words, directions):
    occupied = set()
    for word in words:
        if not place_one_word(grid, word, directions, occupied):
            return False
    return True

def make_puzzle(level):
    settings = LEVELS[level]
    word_pool = [word for word in WORDS if len(word) <= settings["size"]]
    while True:
        words = random.sample(word_pool, settings["word_count"])
        grid = create_grid(settings["size"])
        if place_words(grid, words, settings["directions"]):
            return grid, words

def display_grid(grid):
    print("\n    " + " ".join(f"{number:2}" for number in range(1, len(grid) + 1)))
    for number, row in enumerate(grid, start=1):
        print(f"{number:2} " + " ".join(row))

def word_matches_grid(grid, word, row, col, direction):
    direction_steps = {"H": (0, 1), "V": (1, 0), "D": (1, 1)}
    if direction not in direction_steps:
        return False
    dr, dc = direction_steps[direction]
    start_row = row - 1
    start_col = col - 1
    for index, letter in enumerate(word):
        current_row = start_row + index * dr
        current_col = start_col + index * dc
        if not (0 <= current_row < len(grid) and 0 <= current_col < len(grid)):
            return False
        if grid[current_row][current_col] != letter:
            return False
    return True

def read_high_scores():
    scores = []
    try:
        with open(HIGH_SCORE_FILE, "r", encoding="utf-8") as score_file:
            for line in score_file:
                parts = line.rstrip("\n").split("|", 1)
                if len(parts) == 2:
                    try:
                        scores.append((parts[0], int(parts[1])))
                    except ValueError:
                        continue
    except FileNotFoundError:
        pass
    return scores

def save_high_score(player_name, score):
    scores = read_high_scores()
    scores.append((player_name.replace("|", " "), score))
    scores.sort(key=lambda entry: entry[1], reverse=True)
    scores = scores[:10]
    with open(HIGH_SCORE_FILE, "w", encoding="utf-8") as score_file:
        for name, points in scores:
            score_file.write(f"{name}|{points}\n")

def show_high_scores():
    print("\n===== HIGH SCORES =====")
    scores = read_high_scores()
    if not scores:
        print("No scores have been saved yet.")
        return
    for position, (name, score) in enumerate(scores, start=1):
        print(f"{position:2}. {name:<20} {score} points")

def play_game():
    player_name = input("Enter your name: ").strip() or "Player"
    total_score = 0
    quit_game = False

    print(f"\nWelcome, {player_name}! Find the listed words in the grid.")
    print("Scoring: correct word +2, incorrect guess -1, hint -2, level cleared +3.")
    print("For each word, enter: WORD ROW COLUMN DIRECTION (H, V, or D).")
    print("Type HINT or QUIT when prompted.")

    for level, settings in LEVELS.items():
        grid, words = make_puzzle(level)
        remaining_words = words[:]
        guessed_words = set()
        print(f"\n===== LEVEL {level}: {settings['name']} =====")
        print(f"Find {len(words)} words. Grid size: {settings['size']} x {settings['size']}.")
        display_grid(grid)

        print("Words to find: " + ", ".join(words))

        while remaining_words:
            guess = input("\nWord and location (or HINT/QUIT): ").strip().upper()

            if guess == "QUIT":
                quit_game = True
                break

            if guess == "HINT":
                total_score -= 2
                print(f"Hint: one word begins with '{remaining_words[0][0]}'.")
                print(f"Score: {total_score}")
            else:
                parts = guess.split()
                if len(parts) != 4:
                    print("Enter four items: WORD ROW COLUMN DIRECTION.")
                    continue

                word, row_text, col_text, direction = parts
                if not row_text.isdigit() or not col_text.isdigit():
                    print("Row and column must be numbers.")
                    continue
                row = int(row_text)
                col = int(col_text)

                if word in guessed_words:
                    print("You already found that word. Try another one.")
                elif (word in remaining_words and
                      word_matches_grid(grid, word, row, col, direction)):
                    remaining_words.remove(word)
                    guessed_words.add(word)
                    total_score += 2
                    print(f"Correct location! +2 points. Score: {total_score}")
                else:
                    total_score -= 1
                    print(f"That word or location is incorrect. -1 point. Score: {total_score}")

        if quit_game:
            break
        total_score += 3

        print(f"Level cleared! +3 bonus points. Score: {total_score}")

    print(f"\nThanks for playing, {player_name}. Final score: {total_score}")
    save_high_score(player_name, total_score)
    print("Your score has been saved to the high-score list.")
    return total_score

def main():
    while True:
        print("\n===== Word Vault !!! =====")
        print("1. Play game")
        print("2. View high scores")
        print("3. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            play_game()
        elif choice == "2":
            show_high_scores()
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Please choose 1, 2, or 3.")

if __name__ == "__main__":
    main()
