# randompass

Python script that generates a password in this format:

`word-word-word0*`

Rules:

- the script first requests words from the public Random Word API;
- if that API is unavailable, it falls back to a public online English word list;
- if both online sources are unavailable, it falls back to a bundled offline word list;
- it takes 3 random English words from the available source;
- each word is randomly converted to either lowercase or UPPERCASE;
- at least one word is always forced to UPPERCASE;
- words are joined with `-`, one random digit is appended, and `*` is appended at the end.

## Setup

No API key is required.

Run:

```bash
python3 randompass.py
```

Current sources:

- `https://random-word-api.herokuapp.com/word`
- `https://raw.githubusercontent.com/dwyl/english-words/master/words_alpha.txt`

## Links
- [My GitHub](https://github.com/gitsvitya)
- [My Website](https://svitya.com)
