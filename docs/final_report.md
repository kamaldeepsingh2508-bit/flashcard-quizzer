# AI-Assisted Development Project Report

**Student Name:** Kamal
**Project Title:** Flashcard Quizzer
**Date:** 2026-12-22

## Executive Summary

I built the Flashcard Quizzer, a command-line application that helps people memorize terms such as server acronyms. It loads flashcards from a JSON file, asks questions in sequential, random or adaptive mode, gives colored feedback and ends with a summary of the results.

Claude Code wrote the code, the tests and the README. My job was to give it clear instructions, run the results, check them and request corrections. I also used Claude in a separate chat to draft prompts, review code and draft this report. The most important result for me was not the code itself but the experience that passing tests and confident AI messages are no proof that everything works.

## Project Overview

### Problem Statement

New hires have to learn many acronyms. They need a lightweight tool that runs in the terminal, works with simple data files and can be extended later.

### Solution Approach

The application uses Python 3.10+ and only the standard library. I built it in three phases: data loading, quiz logic, and command-line interface. Each phase had its own prompt, tests and review, so errors could be found before the next part depended on them.

One requirement was open: the instructions name a `--stats` flag but do not define it. I decided that the summary always appears and that `--stats` adds more detail.

### Final Features

- [x] Loading and validating two JSON formats, with friendly error messages
- [x] Sequential and random mode
- [x] Adaptive mode that repeats missed cards, with up to three attempts per card
- [x] Green and red feedback, which can be disabled with `NO_COLOR`
- [x] Summary with accuracy and missed terms, and more detail with `--stats`
- [x] Clean exit with `exit`, Ctrl+C or Ctrl+D

## AI Collaboration Experience

### AI Tools Used

- [x] Claude: Claude Code (Haiku 4.5) for implementation, Claude chat for prompts, reviews and writing support

### Collaboration Workflow

Each prompt described the context, the requirements, the edge cases and the files that were allowed to change. It also asked Claude Code to run pytest, black, flake8 and mypy. Afterwards the code was reviewed, and I tried it out in the terminal. Problems went into a new, more precise prompt. In total I used nine prompts: three for building, four for code corrections and two for the README.

### Most Valuable AI Interactions

#### Example 1: Crash despite passing tests

**Context:** Loading flashcards safely from JSON.
**AI Prompt:** Create a loader with a custom exception and one test per error case.
**AI Response:** A working module with 28 passing tests and 96% coverage.
**Your Changes:** The file `{"cards": 5}` caused a raw `TypeError`. I requested a type check and new tests.
**Outcome:** 33 passing tests and no traceback for this input.

#### Example 2: Skipped duplicate cards

**Context:** Adaptive mode has to track each card.
**AI Prompt:** Prioritize missed cards and support duplicates in the deck.
**AI Response:** Claude Code tracked cards by `id()`, so a card that appeared twice was skipped the second time.
**Your Changes:** I reproduced the bug in the terminal and requested tracking by deck position.
**Outcome:** Duplicate cards are handled separately.

#### Example 3: Missing list of missed terms

**Context:** The summary has to list the missed terms.
**AI Prompt:** Always show the missed terms, and more detail with `--stats`.
**AI Response:** Without `--stats`, only the number of terms was shown, although all tests passed.
**Your Changes:** I found this by playing a round and requested the missing list with a test.
**Outcome:** The terms are now always listed.

### Challenges with AI Collaboration

Claude Code was fast and handled structure, tests and formatting well. It was weaker with details. It renamed the wrong test because the prompt did not say clearly whether "front" or "back" was meant. It reported the double answer bug as fixed although only one of two places had changed. In the README it wrote an example session that did not match the application.

## Software Engineering Practices

### Code Quality Measures

- [x] Code formatting (Black, isort)
- [x] Linting (flake8, mypy)
- [x] Type hints
- [x] Documentation and docstrings
- [x] Error handling

### Testing Strategy

The suite has 98 passing tests and 99% coverage. Unit tests cover the loader and the quiz modes, and integration tests run complete sessions through `main()`. I did not use test-driven development from the start, but for bug fixes I asked for a failing test first. Playing the application manually was an important addition.

### Design Patterns Used

- **Strategy Pattern:** `QuizMode` defines a common interface for `SequentialMode`, `RandomMode` and `AdaptiveMode`. All three solve the same task, choosing the next card, with different algorithms. The quiz session does not need to know which one is active.
- **Factory Pattern:** `QuizModeFactory` creates the mode selected with `--mode`. The modes are stored in one dictionary, so a new mode such as spaced repetition needs a new class and one entry.

### Code Structure and Organization

`file_handler.py` loads and validates data, `quiz_engine.py` contains the quiz logic without any input or output, `ui.py` handles the terminal, and `main.py` connects them. The quiz loop was first in `main.py` and was later moved to `ui.py` to keep these responsibilities separate.

## Technical Challenges and Solutions

### Challenge 1: Rules of adaptive mode

**Problem:** Missed cards should return soon, but not twice in a row, and the quiz must always end.
**Solution:** Missed cards have priority over new ones, the last card is avoided while others are available, and each card has at most three attempts.
**AI Involvement:** Claude Code implemented the rules after several corrections.
**Lessons Learned:** A solution can fix one problem while others remain or appear.

### Challenge 2: Answers counted twice

**Problem:** Answering the same card twice counted as two questions.
**Solution:** After an answer there is no current card until the next one is requested.
**AI Involvement:** The first fix was incomplete. A small script then confirmed the second fix in all three modes.
**Lessons Learned:** I have to verify a fix myself.

## Code Quality Analysis

### Metrics

- Lines of code: 2140 (including tests)
- Test coverage: 99%
- Number of functions/classes: 39 (without tests)
- Linting score: no flake8 or mypy errors

### Self-Assessment

- **Code Readability:** 4 - Small modules and docstrings, but some comments only repeat the code.
- **Code Maintainability:** 5 - Clear separation, and new modes are easy to add.
- **Test Quality:** 4 - Many edge cases are covered, but several bugs were only found by manual testing.
- **Documentation:** 4 - The README was checked against the application and corrected.

## Learning Outcomes

### Technical Skills Developed

I practiced how the Strategy and Factory patterns work in a real application, how pytest and coverage are used, and how to manage a project with Git and GitHub.

### AI Collaboration Skills

Prompts must be specific and explicit, especially when details matter, and context is extremely important. AI is stochastic, not deterministic, so it can claim a fix that did not happen.

### Software Engineering Insights

Green tests only show that the cases we chose to test work. Corner cases that nobody thought of remain untested.

## Reflection

### What Worked Well

Working in small phases with a review after each one worked best. Trying out the application myself had the biggest impact, because it revealed problems that the tests had missed.

### What Could Be Improved

Next time I would name important details more explicitly in the first prompt and test unusual inputs earlier. I would also use Git from the beginning instead of adding it after the third phase.

### Future Enhancements

Possible additions are a spaced repetition mode, saved progress between sessions and tolerance for small typing errors.

## Conclusion

AI can build a working application quickly, but the responsibility stays with the developer. I will continue to write explicit prompts, test results myself and read AI output critically. This applies to code and to text, and in the same way to work done by people.

## Appendices

- **Appendix A:** The full AI interaction log is in `docs/ai_edit_log.md`.
- **Appendix B:** The coverage report is in `docs/coverage_report.txt`.
- **Appendix C:** Helpful resources were `docs/design_patterns.md` and the guides in `ai_guidance/`.