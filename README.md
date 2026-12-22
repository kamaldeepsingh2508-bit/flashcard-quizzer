# Flashcard Quizzer

A command-line flashcard application that quizzes you in sequential, random, or adaptive mode. Load decks from JSON files, get immediate feedback with colored output, and review a summary of missed terms.

## Features

- **Three quiz modes:**
  - **Sequential**: Go through flashcards in deck order
  - **Random**: Shuffle and randomize card order
  - **Adaptive**: Prioritize missed cards, allow up to 3 attempts per card
- **Colored terminal feedback**: Green for correct answers, red for incorrect (respects `NO_COLOR` env var)
- **Missed terms tracking**: Missed terms are always listed; use `--stats` to also see correct/incorrect counts and full Q&A
- **Case-insensitive and whitespace-tolerant**: Accept answers flexibly
- **Two JSON deck formats**: Array or object with `cards` key for flexible deck definitions

## Requirements

- Python 3.10+
- Standard library only (no external dependencies for the application itself)

## Setup

Clone the repository and install development and testing tools:

```bash
git clone https://github.com/kamaldeepsingh2508-bit/flashcard-quizzer.git
cd flashcard-quizzer

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development and testing tools
python -m pip install -r requirements.txt
```

The application itself requires only Python's standard library—no external packages needed to run.

## Usage

```bash
python main.py -f FILE [-m MODE] [--stats]
```

### Flags

- `-f, --file FILE` (required): Path to JSON deck file
- `-m, --mode MODE` (optional): Quiz mode: `sequential`, `random`, or `adaptive` (default: `sequential`)
- `--stats` (optional): Show detailed statistics (correct count, incorrect count, full missed card Q&A)
- `-h, --help`: Show help message

### Examples

```bash
# Sequential mode (deck order)
python main.py --file data/glossary.json

# Random mode with short flag
python main.py -m random -f data/python_basics.json

# Adaptive mode with detailed stats
python main.py -m adaptive --file data/glossary.json --stats
```

### During a quiz

- Type your answer and press Enter
- Type `exit` to quit early
- Press Ctrl+C or Ctrl+D to interrupt

## Example Session

Sequential mode with 3 correct answers and 2 incorrect, then exit:

```
Question: API
Your answer: Correct!

Question: CDN
Your answer: Correct!

Question: CPU
Your answer: Incorrect. The answer is: Central Processing Unit

Question: DNS
Your answer: Correct!

Question: HTTP
Your answer: Incorrect. The answer is: Hypertext Transfer Protocol

Question: IP
Your answer: exit

Quiz Summary
--------------------------------------------------
Total Questions: 5
Accuracy: 60.0%
Missed Terms: 2

Missed Terms:
  - CPU
  - HTTP
```

With `--stats` flag, the summary also includes correct/incorrect counts and full Q&A for missed cards:

```
Correct: 3
Incorrect: 2

Missed Cards:
  Q: CPU
  A: Central Processing Unit
  Q: HTTP
  A: Hypertext Transfer Protocol
```

## Deck Formats

### Format 1: Array of objects

```json
[
  {"front": "API", "back": "Application Programming Interface"},
  {"front": "CDN", "back": "Content Delivery Network"}
]
```

### Format 2: Object with `cards` key

```json
{
  "cards": [
    {"front": "Which keyword defines a function?", "back": "def"},
    {"front": "Which keyword imports a module?", "back": "import"}
  ]
}
```

Both formats are equivalent. Choose whichever you prefer. Fields must be non-empty strings.

### Adding a deck

Create a new JSON file in `data/` using either format, then run:

```bash
python main.py -f data/my_deck.json
```

## Project Structure

```
flashcard-quizzer/
├── main.py                 # CLI entry point, argument parsing
├── utils/
│   ├── file_handler.py    # Flashcard loading and validation
│   ├── quiz_engine.py     # Quiz modes and session management
│   └── ui.py              # Terminal UI and user interaction
├── data/                   # Sample JSON decks
│   ├── glossary.json
│   └── python_basics.json
├── tests/                  # Unit and integration tests
│   ├── test_flashcard_loader.py
│   ├── test_quiz_modes.py
│   └── test_integration.py
├── docs/                   # Documentation
├── ai_guidance/            # Prompting best practices
└── requirements.txt        # Development and testing tools
```

## Architecture

The application uses two key design patterns:

### Strategy Pattern (Quiz Modes)

`QuizMode` is an abstract base class with three concrete implementations:
- `SequentialMode`: Returns cards in original order
- `RandomMode`: Shuffles and returns cards randomly
- `AdaptiveMode`: Prioritizes missed cards (attempted but incorrect), allows up to 3 attempts per card

The `QuizSession` class delegates to the active mode via the strategy interface (`next_card()`, `record_result()`).

### Factory Pattern

`QuizModeFactory` creates quiz modes by name:

```python
mode = QuizModeFactory.create("adaptive", flashcards)
```

This decouples mode selection from mode instantiation. To add a new mode:

1. Create a new class inheriting from `QuizMode`
2. Implement `next_card()` and `record_result()`
3. Register it in `QuizModeFactory._modes`

The factory automatically exposes the new mode in CLI options and help text.

## Running Tests

Run the full test suite with coverage:

```bash
python -m pytest --cov=. --cov-report=html
```

This generates a coverage report in `htmlcov/index.html`. Target: >80% coverage.

## Code Quality Tools

Format code with Black:
```bash
python -m black .
```

Organize imports with isort:
```bash
python -m isort --profile black main.py utils tests
```

Lint with flake8:
```bash
python -m flake8 .
```

Type check with mypy:
```bash
python -m mypy .
```

Run all checks:
```bash
python -m pytest --cov=.
python -m black --check .
python -m flake8 .
python -m mypy .
python -m isort --profile black --check-only main.py utils tests
```
