# AI Edit Log

Project: Flashcard Quizzer

**How I worked:** Claude Code (Haiku 4.5) in the Udacity workspace wrote the code, the tests and the README. I also used Claude in a separate chat to review the results and to draft the prompts. I ran the commands, tested the app in the terminal and sent corrections back to Claude Code. The lessons learned are my own answers, which Claude translated from German.

---

### 2026-12-22 - Loader crashed although all tests passed

**Context:** I needed a module that loads flashcards from JSON in two formats and rejects bad data with a clear message instead of a traceback.

**AI Tool Used:** Claude Code (code and tests), Claude chat (prompt and review)

**Prompt/Request:** Create `utils/file_handler.py` with a frozen `Flashcard` dataclass, a `FlashcardLoadError` exception and `load_flashcards(path)`. The prompt listed every error case, asked for one test per case and named the required tests.

**AI Response:** Claude Code produced the module and 28 passing tests with 96% coverage for `file_handler.py`. black, flake8 and mypy were clean.

**Changes Made:**
- Review found that the value of `"cards"` was never checked. Running the loader on `{"cards": 5}` confirmed it: `TypeError: 'int' object is not iterable`
- Requested a list check, with tests for a number, a string, null and an object
- Replaced the `exists()`/`is_dir()` checks with specific exception handlers around `open()`
- Added line and column to the invalid JSON message, and a test for an unreadable file
- Requested the required tests `test_load_invalid_json` and `test_load_missing_required_field`, which were missing under these names

**Reasoning:** The specification forbids raw tracebacks. The pre-checks ran outside the `try` block and could raise `PermissionError` themselves.

**Outcome:** 33 tests passed and `file_handler.py` reached 100% coverage.

**Lessons Learned:** Green tests do not mean that the whole app works. They only show that the cases we chose to test work. There are always more cases we have not tested yet, such as corner cases.

---

### 2026-12-22 - Wrong test was renamed

**Context:** The specification requires `test_load_missing_required_field`, which checks that cards without a "back" are rejected.

**AI Tool Used:** Claude Code, Claude chat (review)

**Prompt/Request:** "The required tests test_load_invalid_json and test_load_missing_required_field are missing. Rename the matching existing tests, do not duplicate them."

**AI Response:** Claude Code renamed the test for a missing "front" and reported the item as done.

**Changes Made:**
- Requested that this test get its old name back and that the test for a missing "back" be renamed instead
- Requested type hints for the `mock_open` helper instead of a `# type: ignore[misc]` comment

**Reasoning:** The test had the right name but checked the wrong field. The prompt was also not precise enough, because it did not say which test was the matching one.

**Outcome:** The required test now checks a missing "back".

**Lessons Learned:** Prompts have to be specific and explicit when important details matter, such as front versus back. The context is extremely important too, so it has to be part of the prompt.

---

### 2026-12-22 - Adaptive mode skipped duplicate cards

**Context:** I needed the quiz engine with the Strategy pattern for the three modes and a Factory to select them.

**AI Tool Used:** Claude Code, Claude chat (prompt and review)

**Prompt/Request:** Create `utils/quiz_engine.py` with `QuizMode`, three modes, `QuizModeFactory` and `QuizSession`. Adaptive mode should prefer missed cards, not repeat a card directly while others are available, stop after 3 attempts per card and work with duplicate cards.

**AI Response:** Four tests failed at first. Claude Code explained this with the comparison of cards by content and switched to tracking by `id(card)`. The same edit also fixed a second problem that it did not mention: a missed card could be shown twice in a row. Afterwards 65 tests passed.

**Changes Made:**
- Tested a deck that contains the same card object twice. The second card was skipped (`None`)
- Requested tracking by position in the deck
- The next version compared positions for the "not twice in a row" rule too, although the prompt asked for card content. Requested this again with a test for the deck `[A, A, B]`
- Requested a dictionary in the factory instead of an `if/elif` chain, so a new mode only needs one new entry

**Reasoning:** Two cards that are the same object also share the same `id()`, so they shared one state.

**Outcome:** Duplicate cards are tracked separately.

**Lessons Learned:** AI output always has to be viewed critically. A solution can fix the current problem while other problems remain or appear. This is true for people as well as for AI, so I generally check everything critically.

---

### 2026-12-22 - Double answer was only half fixed

**Context:** Each card should count exactly once per answer in the statistics.

**AI Tool Used:** Claude Code, Claude chat (review)

**Prompt/Request:** After a result is recorded there must be no current card until `next_card()` is called. A second `submit_answer()` or `record_result()` must raise `RuntimeError`, in all three modes.

**AI Response:** Claude Code fixed `submit_answer()` in `QuizSession`, but `record_result()` could still be called twice in every mode.

**Changes Made:**
- Before the fix, two answers to one card gave `total_questions: 2`
- Review of the new code showed that the modes did not clear their current card
- Requested a test that runs over all three modes, and then the fix
- Checked the result by running a small script from the review chat in the terminal

**Reasoning:** The modes are used through a common interface, so each one has to follow the same rule.

**Outcome:** The script printed "OK" for `SequentialMode`, `RandomMode` and `AdaptiveMode`.

**Lessons Learned:** An AI is still stochastic, not deterministic. It can say that it fixed something although it did not. That is why I always check again myself whether the thing I wanted to fix is really fixed, instead of relying on the AI's word.

---

### 2026-12-22 - Missed terms were not shown in the summary

**Context:** The CLI should always end with a summary that contains the total questions, the accuracy and a list of missed terms.

**AI Tool Used:** Claude Code, Claude chat (prompt and review)

**Prompt/Request:** Create `utils/ui.py` and `main.py` with the flags `-f`, `-m` and `--stats`, colored feedback, a clean exit and a summary that always lists the missed terms.

**AI Response:** The app worked, but without `--stats` the summary only showed the number of missed terms. The quiz loop was in `main.py`, and the mode names were hardcoded in the help text.

**Changes Made:**
- Found the missing list by playing a round without `--stats`
- Requested that the missed terms are always listed and that `--stats` adds counts and answers
- Requested mode choices from `QuizModeFactory.available_modes()`, and `exit` with surrounding spaces
- Requested that the quiz loop move to `utils/ui.py`

**Reasoning:** The list is a functional requirement. Moving the loop keeps `main.py` limited to arguments and wiring.

**Outcome:** Missed terms are always listed. 98 tests pass with 99% coverage, and black, flake8 and mypy are clean.

**Lessons Learned:** Testing the app myself is extremely important. It shows me what the AI claimed to have solved but did not, and it also helps me find other points that are worth improving.

---

### 2026-12-22 - README contained an invented example

**Context:** The README had to describe the finished app instead of the starter.

**AI Tool Used:** Claude Code, Claude chat (prompt and review)

**Prompt/Request:** Rewrite `README.md` from the real code and run the app to get a real example session.

**AI Response:** The structure was good, but the example session ended after 5 cards although the deck has 10, and it said "2 correct" when 3 answers were correct. The text also described 3 attempts per card as 3 retries.

**Changes Made:**
- Requested a real session that ends with `exit`. The new version had correct numbers, but the typed answers were missing because the input had been piped
- Played the round myself and pasted the real terminal output into the README
- Corrected the descriptions of adaptive mode and `--stats`
- Corrected the isort command and added the clone step to the setup

**Reasoning:** Readers rely on the README, so it has to match the behavior of the app.

**Outcome:** The example session in the README is now the output of a real round, and the descriptions match the app.

**Lessons Learned:** I always read AI-written texts again myself, critically, before I use them.

---

## Summary Statistics

- **Total AI interactions:** 9 prompts to Claude Code (3 build phases, 4 code corrections, 2 for the README), plus the review chat
- **Lines of AI-generated code used:** 2140
- **Lines of AI-generated code modified:** No Python code edited by hand. All code changes went through 4 correction prompts
- **Most helpful AI interaction:** The review of the loader, because it found a crash that 28 passing tests had missed
- **Most challenging AI interaction:** The double answer bug, because the first fix covered only one of two places
- **Biggest lesson learned:** Do not rely on the AI saying that something is fixed. Check it yourself