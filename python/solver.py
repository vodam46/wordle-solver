from collections.abc import Callable
import string
import pathos.multiprocessing as multiprocessing
# import multiprocessing
import os
import time
import itertools

NONEXISTENT, WRONG_PLACE, CORRECT = 0, 1, 2
result_type = list[int]
history_type = dict[str, result_type]
guesser_type = Callable[[history_type], str]


all_words: set[str] = set()
with open("../english.txt") as f:
    all_words |= set(f.read().splitlines())
with open("../valid-wordle-words.txt") as f:
    all_words |= set(f.read().splitlines())
wordlist: list[str] = list(all_words)
print(len(wordlist))




def compare(guess: str, solution: str) -> result_type:
    ret = [NONEXISTENT]*5
    g = list(guess)
    s = list(solution)

    for i, l in enumerate(guess):
        if s[i] == l:
            g[i] = ""
            s[i] = ""
            ret[i] = CORRECT

    for i, l in enumerate(guess):
        if g[i] == "" or ret[i] == CORRECT:
            continue
        if l in s:
            s[s.index(l)] = ""
            g[i] = ""
            ret[i] = WRONG_PLACE

    return ret


def get_filters(history: history_type) -> tuple[
    list[str],
    set[str],
    set[str],
    list[set[str]]
]:
    known = [""]*5
    excluded: set[str] = set()
    included: set[str] = set()
    position_excluded: list[set[str]] = [set() for _ in range(5)]

    for word, result in history.items():
        for i, l in enumerate(word):
            if result[i] == CORRECT:
                known[i] = l
                included.add(l)
            elif result[i] == WRONG_PLACE:
                included.add(l)
                position_excluded[i].add(l)
        for i, l in enumerate(word):
            if result[i] == NONEXISTENT:
                if l in included:
                    position_excluded[i].add(l)
                else:
                    excluded.add(l)
    return known, excluded, included, position_excluded

def filter_func(
    word: str,
    known: list[str],
    included: set[str],
    excluded: set[str],
    excluded_pos: list[set[str]]
):
    for i, (l, r) in enumerate(zip(word, known)):
        if l in excluded or (r != "" and l != r) or l in excluded_pos[i]:
            return False

    for l in included:
        if l not in word:
            return False

    return True


def guess_iterative_single(history: history_type) -> str:
    known, excluded, included, position_excluded = get_filters(history)
    if "" not in known:
        return "".join(known)

    words = list(filter(
        lambda w: filter_func(w, known, included, excluded, position_excluded),
        wordlist
    ))

    frequencies = [{l: 0 for l in string.ascii_lowercase} for _ in range(5)]
    for word in words:
        for i, l in enumerate(word):
            frequencies[i][l] += 1

    freqs: list[dict[str, float]] = [{} for _ in range(5)]
    for i, d in enumerate(frequencies):
        for l, v in d.items():
            freqs[i][l] = abs((v/len(words))-0.5)

    minpos = 0
    minlet = ""
    minval = 10
    for i, d in enumerate(freqs):
        if known[i] != "":
            continue
        for l, v in d.items():
            if v < minval:
                minpos = i
                minlet = l
                minval = v
    known[minpos] = minlet
    newwords = list(filter(
        lambda w: filter_func(w, known, included, excluded, position_excluded),
        wordlist
        ))
    if len(newwords) == 0:
        return words[0]
    return newwords[0]


def guess_iterative_while(history: history_type) -> str:
    known, excluded, included, position_excluded = get_filters(history)
    if "" not in known:
        return "".join(known)

    words = list(filter(
        lambda w: filter_func(w, known, included, excluded, position_excluded),
        wordlist
    ))

    while len(words) > 1:
        frequencies = [{l: 0 for l in string.ascii_lowercase} for _ in range(5)]
        for word in words:
            for i, l in enumerate(word):
                frequencies[i][l] += 1

        freqs: list[dict[str, float]] = [{} for _ in range(5)]
        for i, d in enumerate(frequencies):
            for l, v in d.items():
                freqs[i][l] = abs((v/len(words))-0.5)

        minpos = 0
        minlet = ""
        minval = 10
        for i, d in enumerate(freqs):
            if known[i] != "":
                continue
            for l, v in d.items():
                if v < minval:
                    minpos = i
                    minlet = l
                    minval = v
        known[minpos] = minlet
        newwords = list(filter(
            lambda w: filter_func(w, known, included, excluded, position_excluded),
            wordlist
            ))
        if len(newwords) == 0:
            break
        words = newwords
    return words[0]

basic_guessers = [guess_iterative_single, guess_iterative_while]

def check(history: history_type, words: list[str]) -> str:
    known, excluded, included, position_excluded = get_filters(history)
    if "" not in known:
        return "".join(known)
    filtered = list(filter(
        lambda w: filter_func(w, known, included, excluded, position_excluded),
        wordlist
    ))
    if len(filtered) <= 2:
        return filtered[0]

    return words[len(history)]

def nocheck(history: history_type, words: list[str]) -> str:
    return words[len(history)]


def create_guesser(
    words: list[str],
    checker: Callable[[history_type, list[str]], str],
    backup: guesser_type
) -> guesser_type:
    def guess_26(history: history_type) -> str:
        if len(history) < 5:
            return checker(history, words)
        return backup(history)

    guess_26.__name__ += f" {checker.__name__} ({backup.__name__}) + {str(words)}"
    return guess_26


def create_guessers() -> list[guesser_type]:
    with open("../all") as f:
        word_26s = f.read().splitlines()

    # TODO: the permutations for the check function?
    return [
            create_guesser(words.split(","), checker, backup)
            for checker in (nocheck, check)
            for backup in basic_guessers
            for words in word_26s
            ]



def play_game(guesser: guesser_type, solution: str) -> int:
    history: history_type = {}
    steps = 0
    while True:
        steps += 1
        g = guesser(history)
        if g == solution:
            return steps
        history[g] = compare(g, solution)

def caller_func(t: tuple[guesser_type, str]) -> tuple[str, int]:
    guesser, solution = t
    return solution, play_game(guesser, solution)


guessers: list[guesser_type] = (
        []
        + create_guessers()
        + basic_guessers
        )


def play_all(guesser: guesser_type) -> dict[str, int]:

    with multiprocessing.Pool() as pool:
        ret: dict[str, int] = {}
        for i, (word, steps) in enumerate(pool.imap_unordered(caller_func, ((guesser, word) for word in wordlist))):
            print('\r'+word+' '+str(steps)+' '+str(i/len(wordlist)), end=' '*10)
            ret[word] = steps
        return ret

    # steps: dict[str, int] = {}
    # for i, word in enumerate(wordlist):
    #     start = time.time()
    #     steps[word] = play_game(guesser, word)
    #     end = time.time()
    #     print('\r'+word+' '+str(i)+'/'+str(len(wordlist)), end-start, end=' '*10)
    # return steps


def run_tests():
    for guesser in guessers:
        print(guesser.__name__)
        result = play_all(guesser)
        print('\r'+str(sum(result.values())/len(wordlist)))


if __name__ == "__main__":
    run_tests()
