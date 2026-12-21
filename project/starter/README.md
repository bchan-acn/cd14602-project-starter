# Flashcard Quizzer

A command-line application that loads flashcards from a JSON deck and quizzes you in sequential, random, or adaptive mode. It gives immediate feedback after each answer and prints a session summary at the end.

## Features

- **Three quiz modes**
  - `sequential`: cards in deck order (default)
  - `random`: cards in shuffled order
  - `adaptive`: after the first pass, cards you missed are asked again, and the summary reports what you still missed after the retry
- **Answer normalization**: answers are compared case-insensitively and ignoring surrounding whitespace, so `  dns ` matches `DNS`.
- **Immediate feedback**: `Correct!` or `Incorrect. The answer is: ...` after every card.
- **Session statistics**: total questions asked, accuracy percentage, and the list of missed terms.
- **Two deck formats**: a top-level JSON array, or an object with a `cards` array.
- **Clear errors**: missing files, malformed JSON, empty decks, invalid cards, and unknown modes print an error and exit with status 1. Ctrl+C or Ctrl+D ends the quiz cleanly (status 130).

## Project layout

```
starter/
├── main.py                 # CLI entry point (argparse, quiz loop wiring)
├── data/                   # Sample flashcard decks
│   ├── glossary.json       # Array format: [{"front": ..., "back": ...}]
│   └── python_basics.json  # Object format: {"cards": [...]}
├── utils/
│   ├── data_loader.py      # Deck loading and validation
│   ├── quiz_modes.py       # Strategy classes and QuizModeFactory
│   ├── quiz_engine.py      # QuizEngine, answer checking, QuizStats
│   └── ui.py               # Prompts, feedback, and summary output
├── tests/
│   └── test_flashcard_quizzer.py  # pytest suite (30 tests, 96% coverage)
├── docs/
│   ├── ai_edit_log.md      # AI interaction log
│   ├── report_template.md  # Final report
│   └── design_patterns.md  # Pattern reference
├── ai_guidance/            # Prompting and code review guides
├── .claude/                # Claude Code configuration and slash commands
└── requirements.txt        # pytest, pytest-cov, black, flake8, mypy, ...
```

## Setup

Requires Python 3.9 or newer.

```bash
cd project/starter
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Usage

```bash
python main.py --help
python main.py --mode sequential --file data/glossary.json
python main.py -m random -f data/python_basics.json
python main.py -m adaptive -f data/python_basics.json
```

| Flag | Default | Description |
| --- | --- | --- |
| `-f`, `--file` | `data/glossary.json` | Path to a JSON deck |
| `-m`, `--mode` | `sequential` | `sequential`, `random`, or `adaptive` |

### Example session

```
Starting sequential quiz: 10 cards
Question: API
Your answer: application programming interface
Correct!
Question: CDN
Your answer: Content Distribution Network
Incorrect. The answer is: Content Delivery Network
...

Session Summary
Total Questions: 10
Accuracy: 90.0%
Missed Terms:
- CDN
```

### Deck formats

```json
[{"front": "API", "back": "Application Programming Interface"}]
```

```json
{"cards": [{"front": "API", "back": "Application Programming Interface"}]}
```

Every card needs non-empty `front` and `back` text. Add your own decks to `data/`.

## Testing and quality checks

```bash
python -m pytest --cov=utils --cov=main --cov-report=term-missing   # 96% coverage
python -m black --check .
python -m flake8 .
python -m mypy .
```

## License

[License](../../LICENSE.txt)
