"""Generate data files for benchmarks and tests.

Three data types are generated:
- English words (real common words, varied combinations)
- DNA sequences (random sequences of A, C, G, T)
- Random strings (random alphanumeric characters)
"""

import random
import string
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_FOLDER = ROOT / "data"


COMMON_WORDS = [
    "apple", "banana", "orange", "grape", "mango", "lemon", "cherry", "peach",
    "plum", "melon", "fig", "lime", "pear", "kiwi", "date", "olive", "coconut",
    "computer", "science", "python", "university", "student", "professor",
    "library", "database", "network", "system", "memory", "process", "thread",
    "window", "keyboard", "monitor", "printer", "router", "server", "client",
    "house", "garden", "street", "city", "country", "village", "mountain",
    "river", "forest", "ocean", "island", "bridge", "castle", "church",
    "music", "guitar", "piano", "violin", "trumpet", "drums", "flute",
    "book", "paper", "pencil", "table", "chair", "door", "floor", "ceiling",
    "water", "fire", "earth", "wind", "cloud", "rain", "snow", "ice",
    "sun", "moon", "star", "planet", "galaxy", "space", "rocket", "orbit",
    "football", "tennis", "swimming", "running", "cycling", "boxing", "skiing",
    "bread", "butter", "cheese", "milk", "sugar", "salt", "flour", "rice",
    "school", "teacher", "class", "lesson", "exam", "grade", "lecture", "study",
    "train", "airplane", "bicycle", "motorcycle", "truck", "ferry", "subway",
    "doctor", "hospital", "medicine", "patient", "nurse", "pharmacy", "surgery",
    "flower", "grass", "tree", "leaf", "root", "branch", "seed", "soil",
    "dog", "cat", "bird", "fish", "horse", "rabbit", "snake", "spider",
    "red", "blue", "green", "yellow", "purple", "black", "white", "brown",
    "happy", "angry", "tired", "hungry", "curious", "brave", "quiet", "loud",
    "fast", "slow", "big", "small", "heavy", "light", "warm", "cold",
    "language", "culture", "history", "economy", "politics", "society", "art",
    "energy", "power", "force", "speed", "distance", "time", "weight", "size",
]


def make_dna_string(length):
    bases = "ACGT"
    result = ""
    for _ in range(length):
        result = result + random.choice(bases)
    return result


def make_random_string(length):
    letters = string.ascii_letters + string.digits
    result = ""
    for _ in range(length):
        result = result + random.choice(letters)
    return result


def make_words(count):
    words = []
    suffixes = ["", "s", "ed", "ing", "er", "est", "ly", "ness", "tion", "ment"]

    for i in range(count):
        base = COMMON_WORDS[i % len(COMMON_WORDS)]
        suffix = suffixes[(i // len(COMMON_WORDS)) % len(suffixes)]
        word = base + suffix
        if word not in words:
            words.append(word)
        else:
            words.append(base + "_" + str(i))

    return words


def write_lines(path, lines):
    with open(path, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")


def main():
    random.seed(42)
    DATA_FOLDER.mkdir(exist_ok=True)

    count = 20000

    words = make_words(count)
    write_lines(DATA_FOLDER / "words_sample.txt", words)
    print("Written", len(words), "words to words_sample.txt")

    dna_strings = []
    for _ in range(count):
        dna_strings.append(make_dna_string(20))
    write_lines(DATA_FOLDER / "dna_sample.txt", dna_strings)
    print("Written", len(dna_strings), "DNA sequences to dna_sample.txt")

    random_strings = []
    for _ in range(count):
        random_strings.append(make_random_string(12))
    write_lines(DATA_FOLDER / "random_strings_sample.txt", random_strings)
    print("Written", len(random_strings), "random strings to random_strings_sample.txt")


if __name__ == "__main__":
    main()
