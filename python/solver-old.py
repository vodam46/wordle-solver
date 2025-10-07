debug_mode = False
import sys
import random
import string
import time
import multiprocessing

all_words: set[str] = set()
with open("./english.txt") as f:
    all_words |= set(f.read().splitlines())
with open("./valid-wordle-words.txt") as f:
    all_words |= set(f.read().splitlines())

wordlist: list[str] = list(all_words)

if len(sys.argv) >= 2:
    solution = sys.argv[1]
    if solution not in wordlist:
        wordlist.append(solution)
else:
    solution = random.choice(wordlist)

def compare(guess: str, word: str) -> list[int]:
    ret = [0, 0, 0, 0, 0]
    g = list(guess)
    w = list(word)
    for i, l in enumerate(g):
        if w[i] == l:
            ret[i] = 2
            w[w.index(l)] = ""
    for i, l in enumerate(g):
        if ret[i] == 0 and l != "" and l in w:
            ret[i] = 1
            w[w.index(l)] = ""
    return ret

def filter(word: str, known: list[str], included: set[str], excluded: set[str],
           excluded_pos: list[set[str]]):
    for i, l in enumerate(known):
        if l != "" and word[i] != l:
            return False

    for i, l in enumerate(word):
        if l in excluded_pos[i]:
            return False

    for l in included:
        if l not in word:
            return False

    for l in word:
        if l in excluded:
            return False
    return True


def guess_iterative(previous: dict[str, list[int]]) -> str:
    known = ["", "", "", "", ""]
    included: set[str] = set()
    excluded: set[str] = set()
    excluded_pos: list[set[str]] = [set() for _ in range(5)]
    for k, res in previous.items():
        for i, l in enumerate(k):
            if debug_mode: print(i, l, res[i])
            if res[i] == 2:
                included.add(l)
                known[i] = l
            elif res[i] == 1:
                included.add(l)
                excluded_pos[i].add(l)

        for i, l in enumerate(k):
            if res[i] == 0 and l not in included:
                excluded.add(l)

    if "" not in known:
        return ''.join(known)

    index = known.index("")

    frequency = {}
    for l in string.ascii_lowercase:
        frequency[l] = 0

    for word in wordlist:
        if filter(word, known, included, excluded, excluded_pos):
            frequency[word[index]] += 1

    l = max(frequency, key=frequency.get)
    known[index] = l
    if debug_mode: print(known, included, excluded, excluded_pos)
    for word in wordlist:
        if filter(word, known, included, excluded, excluded_pos):
            return word
    return ""


with open("all") as f:
    word_26s = f.read().splitlines()


def create_guesser(words: list[str]):
    def guess_all(previous: dict[str, list[int]]) -> str:
        if len(previous) < 5:
            return words[len(previous)]
        return guess_iterative(previous)
    guess_all.__name__ += ' ' + str(words)
    return guess_all


def create_guesser_2(words: list[str]):
    def guess_all2(previous: dict[str, list[int]]) -> str:
        if len(previous) < 5:
            known = ["", "", "", "", ""]
            included: set[str] = set()
            excluded: set[str] = set()
            excluded_pos: list[set[str]] = [set()]*5
            for k, res in previous.items():
                for i, l in enumerate(k):
                    if res[i] == 0:
                        excluded.add(l)
                    elif res[i] == 1:
                        included.add(l)
                        excluded_pos[i].add(l)
                    elif res[i] == 2:
                        known[i] = l

            if "" not in known:
                return ''.join(known)

            eligible = []
            for word in wordlist:
                if filter(word, known, included, excluded, excluded_pos):
                    eligible.append(word)

            if len(eligible) <= 2:
                return eligible[0]
            return words[len(previous)]

        return guess_iterative(previous)

    guess_all2.__name__ += ' ' + str(words)
    return guess_all2


def play_game(guesser, solution):
    history = {}
    steps = 0
    while True:
        steps += 1
        g = guesser(history)
        if debug_mode or g == "" or g in history: print(g, solution)
        if g == solution:
            break
        history[g] = compare(g, solution)
    print('\r', solution, len(wordlist), end='')
    return steps

def caller(i):
    word = wordlist[i]
    return word, play_game(guesser, word)

def play_all(guesser) -> dict[str, int]:
    step_count = {}
    with multiprocessing.Pool() as p:
        s = p.map(caller, range(len(wordlist)))

    for word, steps in s:
        step_count[word] = steps

    return step_count

guessers = [
        guess_iterative, # 7.442275328172332
        ] \
    + [create_guesser(line.split(","))
                 for line in word_26s] \
    + [create_guesser_2(line.split(","))
                 for line in word_26s] \

if __name__ == "__main__":
    for guesser in guessers:
        print(guesser.__name__)
        s = time.time()
        g = play_all(guesser)
        e = time.time()
        print(sum(g.values()) / len(wordlist), e-s)
