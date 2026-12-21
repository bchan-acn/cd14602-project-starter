# AI Edit Log

**Instructions:** Use this document to track all your interactions with AI assistants during the project. This log will help you reflect on your AI collaboration process and demonstrate your learning journey.

## How to Use This Log

For each AI interaction, create a new entry with the following structure:

### Entry Template
```
## [Date] - [Brief Description]

**Context:** What were you trying to accomplish?
**AI Tool Used:** Claude/ChatGPT/Copilot/etc.
**Prompt/Request:** What exactly did you ask the AI?
**AI Response:** Summary of what the AI generated (don't copy entire code blocks)
**Changes Made:** What modifications did you make to the AI's suggestions?
**Reasoning:** Why did you make those changes?
**Outcome:** What was the final result?
**Lessons Learned:** What did you learn from this interaction?
```

---

## Example Entry

> This entry shows the expected level of detail. It does **not** count toward your five required entries. Delete it before you submit.

### 2024-01-15 - Flashcard Loader Validation

**Context:** I needed a module that loads flashcards from a JSON file and rejects bad data with a clear message instead of a traceback.

**AI Tool Used:** Claude Code

**Prompt/Request:** "Create `data_loader.py` with a function that loads flashcards from a JSON file. Support both a plain list of `{"front", "back"}` objects and a `{"cards": [...]}` wrapper. Raise a custom exception with a helpful message if the file is missing, the JSON is malformed, or a card has no `back`. Use type hints."

**AI Response:** Claude generated a `load_flashcards()` function and a `FlashcardLoadError` exception. It handled both JSON formats and a missing file, but it caught every exception with a bare `except:` and only checked for `front`.

**Changes Made:** 
- Replaced the bare `except:` with specific `FileNotFoundError` and `json.JSONDecodeError` handlers
- Added validation that every card has non-empty `front` and `back` strings
- Added the card's position to the error message so the user can find the bad entry

**Reasoning:** 
- A bare `except:` hides real bugs, including `KeyboardInterrupt`
- A card without a `back` would break the quiz loop later, far from the cause
- A message that names the bad card is far easier to act on

**Outcome:** The loader now rejects bad decks with one readable line, and `test_load_missing_required_field` passes.

**Lessons Learned:** 
- AI covered the happy path well but under-specified the error handling
- Naming the exact failure cases in the prompt produced better code than asking for "error handling"
- Each requirement in the prompt should map to a test

---

## Your Log Entries

### 2026-12-03 - JSON Deck Loader and Validation

**Context:** The loader needed to support both array decks and `{"cards": [...]}` decks while failing with helpful messages instead of tracebacks.

**AI Tool Used:** GitHub Copilot

**Prompt/Request:** Implement the loader with non-empty front/back validation, missing-file handling, malformed-JSON handling, and support for both documented JSON formats.

**AI Response:** Copilot created `utils/data_loader.py`, a custom `FlashcardLoadError`, and format-specific validation. The initial implementation needed formatting and a few type-safety refinements.

**Changes Made:** I kept specific exception handlers, added card-position errors, normalized surrounding whitespace, and added tests for both formats and invalid input.

**Reasoning:** Validation at the ingestion boundary prevents malformed deck data from failing unpredictably in the quiz loop.

**Outcome:** Both sample decks load successfully, and invalid decks produce clear, testable errors.

**Lessons Learned:** Naming exact failure cases in a prompt produces stronger validation than asking for generic error handling.

---

### 2026-12-03 - Quiz Mode Strategy and Factory

**Context:** Sequential, random, and adaptive ordering needed a shared interface and runtime selection.

**AI Tool Used:** GitHub Copilot

**Prompt/Request:** Implement the Strategy pattern for quiz ordering and a Factory that maps CLI mode names to classes.

**AI Response:** Copilot proposed `QuizMode`, `SequentialMode`, `RandomMode`, `AdaptiveMode`, and `QuizModeFactory`.

**Changes Made:** I added deterministic seed support for random tests and explicit missed-card state for adaptive mode. I also rejected unknown mode names at the factory boundary.

**Reasoning:** One common interface allows the engine to run any mode without mode-specific branches. The factory keeps CLI selection separate from implementation details.

**Outcome:** The factory and all three strategies are covered by tests.

**Lessons Learned:** A clear interface makes behavior easy to extend and makes each strategy independently testable.

---

### 2026-12-03 - Text Answer Quiz Engine

**Context:** The project specification required typed answers, case-insensitive comparison, immediate feedback, and session statistics.

**AI Tool Used:** GitHub Copilot

**Prompt/Request:** Separate quiz execution from terminal input and add answer comparison, accuracy, missed terms, and a summary table.

**AI Response:** Copilot added `utils/quiz_engine.py` and `utils/ui.py`, with `QuizEngine.run()` accepting a prompt callback.

**Changes Made:** I corrected the callback typing, kept answer normalization in the engine, and ensured adaptive missed-card tracking used engine results.

**Reasoning:** Separation keeps the quiz rules independent from terminal display and makes answer logic easy to test.

**Outcome:** The app now accepts typed answers, shows Correct or Incorrect feedback, and reports total questions and accuracy.

**Lessons Learned:** A callback is useful when core logic must remain independent from input/output implementation.

---

### 2026-12-03 - Adaptive Retry Correction

**Context:** The adaptive mode originally prioritized missed cards only before the initial pass. The Definition of Done requires missed cards to influence later practice.

**AI Tool Used:** GitHub Copilot

**Prompt/Request:** Implement adaptive retries so cards missed in the opening pass are asked again before the session ends.

**AI Response:** Copilot added an adaptive retry loop. Initial tests then exposed duplicate missed-term entries when `_ask_card()` already updated the summary.

**Changes Made:** I removed the duplicate caller-side append and added tests for missed-card retry and successful retry behavior.

**Reasoning:** Each card result should have one owner responsible for updating statistics and missed terms.

**Outcome:** Adaptive sessions now include retries and 18 engine tests pass.

**Lessons Learned:** Tests should verify not only state changes but also repeated effects and duplicate side effects.

---

### 2026-12-03 - Quality and Coverage Alignment

**Context:** The project required more than 80% coverage, passing tests, Black formatting, flake8 cleanliness, and mypy correctness.

**AI Tool Used:** GitHub Copilot

**Prompt/Request:** Run the test suite with coverage and all quality tools, then repair only issues found in project source.

**AI Response:** Copilot identified implicit Optional types and two flake8 line-length findings. It also measured application coverage at 96% using `python -m pytest --cov=utils --cov=main --cov-report=term-missing`.

**Changes Made:** I updated type annotations, structurally wrapped expressions, formatted with Black, and reran each tool.

**Reasoning:** Static quality checks catch interface and style defects that runtime happy-path tests may miss.

**Outcome:** The project passes pytest, Black, flake8, and mypy with source coverage above 80%.

**Lessons Learned:** Running tools after each substantive edit is faster and more reliable than batching corrections at the end.

---

## Tips for Effective AI Collaboration

### 1. Be Specific in Your Requests
- ❌ "Write a function"
- ✅ "Write a function that validates email addresses using regex, returns a boolean, and includes proper error handling"

### 2. Provide Context
- Include relevant code snippets
- Explain the larger goal
- Mention any constraints or requirements

### 3. Review and Understand
- Never copy AI code without understanding it
- Ask for explanations of complex logic
- Test the code before accepting it

### 4. Iterate and Refine
- Use follow-up questions to improve the code
- Ask for alternative implementations
- Request code reviews and suggestions

### 5. Document Your Process
- Keep detailed notes in this log
- Explain your decision-making process
- Track what works and what doesn't

## Common AI Collaboration Patterns

### Code Generation
- Initial implementation of classes/functions
- Boilerplate code creation
- Test case generation

### Code Review
- Ask AI to review your code for issues
- Request suggestions for improvements
- Get feedback on code structure

### Problem Solving
- Debugging help
- Algorithm suggestions
- Architecture advice

### Learning and Explanation
- Ask for explanations of complex concepts
- Request examples of design patterns
- Get guidance on best practices

## Reflection Questions

As you work through the project, consider these questions:

1. **What types of tasks did AI help with most effectively?**
2. **Where did you need to make the most modifications to AI suggestions?**
3. **What patterns did you notice in AI strengths and weaknesses?**
4. **How did your prompting technique improve over time?**
5. **What would you do differently in future AI collaborations?**

## Summary Statistics

At the end of your project, fill out these statistics:

- **Total AI interactions:** ___
- **Lines of AI-generated code used:** ___
- **Lines of AI-generated code modified:** ___
- **Most helpful AI interaction:** ___
- **Most challenging AI interaction:** ___
- **Biggest lesson learned:** ___

---

**Note:** This log is a required component of your final project report. Be thorough and honest in your documentation to demonstrate your learning process and AI collaboration skills.