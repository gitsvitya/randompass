import json
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


RANDOM_WORD_API_URL = "https://random-word-api.herokuapp.com/word"
WORD_LIST_URL = "https://raw.githubusercontent.com/dwyl/english-words/master/words_alpha.txt"
WORD_COUNT = 3
MIN_WORD_LENGTH = 3
MAX_WORD_LENGTH = 10
MAX_API_ATTEMPTS = 3
DIGITS = "1234567890"
OFFLINE_WORDS = [
    "anchor",
    "basket",
    "candle",
    "dragon",
    "forest",
    "garden",
    "harbor",
    "island",
    "jacket",
    "kitten",
    "ladder",
    "market",
    "notebook",
    "orange",
    "pencil",
    "rocket",
    "silver",
    "ticket",
    "velvet",
    "window",
]
RNG = random.SystemRandom()


def fetch_json(url: str) -> object:
    request = urllib.request.Request(url, headers={"User-Agent": "randompass/1.0"})
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.load(response)


def fetch_words_from_random_word_api(count: int) -> list[str]:
    params = {
        "number": str(count * 4),
    }
    url = f"{RANDOM_WORD_API_URL}?{urllib.parse.urlencode(params)}"

    words = []
    seen_words = set()

    for _ in range(MAX_API_ATTEMPTS):
        payload = fetch_json(url)
        if not isinstance(payload, list):
            continue

        for item in payload:
            if not isinstance(item, str):
                continue

            word = item.strip()
            normalized = word.lower()

            if normalized in seen_words:
                continue
            if not word.isalpha():
                continue
            if not MIN_WORD_LENGTH <= len(word) <= MAX_WORD_LENGTH:
                continue

            seen_words.add(normalized)
            words.append(word)

            if len(words) == count:
                return words

        time.sleep(0.2)

    raise RuntimeError("Failed to fetch enough random words from Random Word API.")


def fetch_words_from_word_list(count: int) -> list[str]:
    request = urllib.request.Request(WORD_LIST_URL, headers={"User-Agent": "randompass/1.0"})
    with urllib.request.urlopen(request, timeout=10) as response:
        content = response.read().decode("utf-8")

    candidates = []
    for raw_word in content.splitlines():
        word = raw_word.strip()
        if not word.isalpha():
            continue
        if not MIN_WORD_LENGTH <= len(word) <= MAX_WORD_LENGTH:
            continue
        candidates.append(word)

    if len(candidates) < count:
        raise RuntimeError("Not enough valid words were loaded from the online word list.")

    return RNG.sample(candidates, count)


def fetch_words_from_offline_list(count: int) -> list[str]:
    candidates = [
        word
        for word in OFFLINE_WORDS
        if word.isalpha() and MIN_WORD_LENGTH <= len(word) <= MAX_WORD_LENGTH
    ]
    if len(candidates) < count:
        raise RuntimeError("Not enough valid words are available in the offline word list.")

    return RNG.sample(candidates, count)


def randomize_case(word: str) -> str:
    return word.upper() if RNG.choice((True, False)) else word.lower()


def build_password(words: list[str]) -> str:
    if not words:
        raise RuntimeError("Cannot build a password without words.")

    uppercase_index = RNG.randrange(len(words))
    randomized_words = []

    for index, word in enumerate(words):
        if index == uppercase_index:
            randomized_words.append(word.upper())
        else:
            randomized_words.append(randomize_case(word))

    return "-".join(randomized_words) + RNG.choice(DIGITS) + "*"


def fetch_random_words(count: int) -> list[str]:
    try:
        return fetch_words_from_random_word_api(count)
    except (OSError, TimeoutError, urllib.error.URLError, json.JSONDecodeError, RuntimeError):
        pass

    try:
        return fetch_words_from_word_list(count)
    except (OSError, TimeoutError, urllib.error.URLError, UnicodeDecodeError, RuntimeError):
        return fetch_words_from_offline_list(count)


def main() -> None:
    try:
        words = fetch_random_words(WORD_COUNT)
    except urllib.error.URLError as exc:
        print(f"Failed to load words from online sources: {exc}", file=sys.stderr)
        raise SystemExit(1)
    except json.JSONDecodeError as exc:
        print(f"Failed to decode API response: {exc}", file=sys.stderr)
        raise SystemExit(1)
    except RuntimeError as exc:
        print(f"Failed to build password: {exc}", file=sys.stderr)
        raise SystemExit(1)

    print(build_password(words))


if __name__ == "__main__":
    main()
