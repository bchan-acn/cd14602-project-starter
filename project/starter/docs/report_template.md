# AI-Assisted Development Project Report

**Student Name:** Benton Chan
**Project Title:** Flashcard Quizzer
**Date:** 2026-12-03

## Executive Summary

I built a modular Flashcard Quizzer that loads JSON decks, presents typed-answer questions, supports sequential, random, and adaptive modes, validates input, and reports session statistics. The project separates JSON loading, quiz execution, mode strategies, terminal interaction, and tests.

I used GitHub Copilot as an implementation and review tool. I reviewed generated modules and corrected type safety, answer semantics, adaptive retries, lint findings, and test coverage before completion.

## Project Overview

### Problem Statement

New employees, students, and other learners frequently need a lightweight study tool for memorizing definitions and terminology. A terminal application is useful because it can run without a graphical interface or external service. The application needed to load local JSON data, present a predictable quiz loop, support varied ordering behavior, and provide immediate and end-of-session feedback.

### Solution Approach

I organized the application around small modules. `main.py` parses command-line options and coordinates loading, mode creation, and UI output. `utils/data_loader.py` owns JSON parsing and validation. `utils/quiz_engine.py` owns answer checking, session totals, and adaptive retry behavior. `utils/quiz_modes.py` contains the Strategy implementations and Factory. `utils/ui.py` owns terminal prompts and summary presentation.

The project is implemented in Python. pytest provides tests and coverage measurement. Black checks formatting, flake8 checks lint rules, and mypy checks source types. The project also includes two JSON deck formats: one top-level array and one object containing a `cards` array.

### Final Features

- JSON loading from both supported deck formats
- Validation for missing files, malformed JSON, empty decks, and invalid cards
- Sequential, shuffled-random, and adaptive quiz modes
- Case-insensitive, whitespace-tolerant answer checking
- Immediate Correct or Incorrect feedback
- Accuracy, total-question, and missed-term summary statistics
- Adaptive retry rounds for cards answered incorrectly
- Command-line help and short or long mode/file options

## AI Collaboration Experience

### AI Tools Used

- [x] GitHub Copilot
- [ ] Claude
- [ ] ChatGPT
- [ ] Other

### Collaboration Workflow

I began with specific prompts that described the module responsibility, supported input formats, constraints, and tests. I asked for one implementation surface at a time rather than requesting the entire application in an underspecified prompt. This kept the generated code easier to review and helped connect each change to observable behavior.

After generation, I checked the source rather than accepting it immediately. I ran focused tests, full tests, coverage, and quality tools. I asked for corrections when generated behavior differed from the specification or when static checks found concrete issues.

My review process was: understand the intended responsibility, trace one example through the code, run the relevant test, inspect failures, correct the producing module, and rerun the same check. This process surfaced issues including implicit Optional annotations, line-length findings, and adaptive missed-term bookkeeping.

### Most Valuable AI Interactions

The data loader interaction was valuable because the initial goal was broad, but the acceptance criteria were specific. The assistant handled JSON formats and custom exceptions. I strengthened it with specific file and JSON exceptions, card-position messages, non-empty text validation, and tests for malformed structures.

The Strategy and Factory interaction was also important. It established a single `QuizMode` interface and concrete mode classes. I retained this structure and added deterministic random seeds for testing. The Factory prevented CLI code from needing to know each strategy's constructor details.

The quiz engine interaction improved separation of concerns. The engine accepted a prompt callback, allowing answer rules and statistics to be tested independently from terminal input. I added type annotations and corrected adaptive retry accounting after tests exposed duplicate missed-term entries.

Finally, quality-tool interactions taught me to treat check failures as facts rather than style preferences. Mypy identified implicit Optional parameters, flake8 identified overlong source lines, and coverage showed that the project had moved above the 80% threshold. Each change was narrowly corrected and revalidated.

### Challenges with AI Collaboration

AI-generated code initially emphasized the happy path and did not fully demonstrate typed-answer comparison or session reporting until those requirements were explicit. Adaptive behavior also required more than sorting the deck once.

Tests were strongest when they drove observable behavior through the public interface. Card-specific adaptive tests verified retry count and final missed terms, distinguishing one retry pass from duplicate or omitted accounting.

## Software Engineering Practices

### Code Quality Measures

- [x] Code formatting with Black
- [x] Linting with flake8
- [x] Type checking with mypy
- [x] Type hints across source modules
- [x] Boundary and runtime error handling
- [x] Unit tests for loaders, strategies, engines, and CLI arguments

### Testing Strategy

The test suite covers valid array and object decks, missing files, malformed JSON, empty decks, invalid cards, all quiz factories, sequential ordering, seeded random ordering, adaptive missed-card state, answer normalization, session accuracy, and adaptive retries.

Coverage is measured through pytest-cov. The implementation exceeded the project target of 80%. Tests are focused on pure behavior wherever possible, with the CLI parser tested separately from terminal interaction.

### Design Patterns Used

**Strategy:** `QuizMode`, `SequentialMode`, `RandomMode`, and `AdaptiveMode` define interchangeable card-ordering behavior. `QuizEngine` depends on the strategy interface instead of branching on mode names.

**Factory:** `QuizModeFactory.create()` maps the CLI mode string to a concrete strategy. This centralizes object creation and makes unsupported modes produce a clear error.

### Code Structure and Organization

The project uses a modular layout. The loader validates external JSON, the engine owns quiz rules, the strategy module owns ordering behavior, and the UI module owns terminal presentation. `main.py` is an orchestration entry point rather than a single monolithic implementation.

## Technical Challenges and Solutions

### Challenge 1: Supporting Two JSON Formats

**Problem:** Decks can be represented as either a top-level list or an object with a `cards` key.

**Solution:** The loader checks the top-level type and extracts or rejects data before card validation.

**AI Involvement:** Copilot implemented the initial parsing structure. I added precise validation and tests for malformed cases.

**Lessons Learned:** External data should be normalized into one internal representation before application logic receives it.

### Challenge 2: Adaptive Retry Accounting

**Problem:** Missed cards needed to affect a session repeatedly, without duplicating them in the final summary or accidentally counting the same outcome twice.

**Solution:** The engine records each initial result, identifies missed cards, retries them once, and finalizes missed terms from retry outcomes.

**AI Involvement:** Copilot contributed the retry structure. I identified the duplicate bookkeeping and added tests that expose it.

**Lessons Learned:** State updates need one clear owner, especially in loops that transform behavior between passes.

## Code Quality Analysis

### Metrics

- Test suite: 30 tests
- Code coverage: 96% (`python -m pytest --cov=utils --cov=main`)
- Source modules: main.py plus loader, engine, modes, and UI modules
- flake8: No project-source lint findings
- Black: All checked Python files formatted
- mypy: No source type errors

### Self-Assessment

- **Code Readability:** 5 - Responsibilities are divided into small modules with descriptive names.
- **Code Maintainability:** 5 - Mode behavior is replaceable through Strategy and object creation is centralized.
- **Test Quality:** 4 - Tests cover loader, strategy, engine, and CLI behavior, but terminal interaction could have more direct integration coverage.
- **Documentation:** 4 - The AI log and report are complete, while README changes remain intentionally reserved by the project instruction.

## Learning Outcomes

### Technical Skills Developed

I strengthened Python skills in JSON validation, dataclasses, abstract classes, random shuffling, argparse, callbacks, type hints, pytest, coverage, and static quality tools.

### AI Collaboration Skills

I learned that effective prompting should state the module, behavior, constraints, examples, and validation strategy. I also learned to inspect generated code and ask targeted follow-up prompts instead of accepting a large implementation wholesale.

### Software Engineering Insights

The project demonstrated the benefit of separating parsing, policies, UI, and orchestration. Strategy and Factory patterns reduced conditionals and made quiz modes independently understandable. Tests were most useful when they asserted observable outcomes rather than implementation details.

## Reflection

### What Worked Well

The modular design allowed each area to be implemented and reviewed separately. Test-first and post-edit validation caught mismatches quickly. The Strategy and Factory patterns make it straightforward to add a future repetition or spaced-review mode.

### What Could Be Improved

Terminal integration could be tested through injected input and output rather than callback behavior alone. Adaptive mode could support configurable retry limits or weighted scheduling, with additional file-system error tests.

### Future Enhancements

A future version could save learner progress, import additional deck formats, and support repeated sessions. It could also export statistics or use weighted mastery scores for prompt selection.

## Conclusion

The project evolved from an empty starter into a tested, modular CLI application. It demonstrates clear architecture, robust JSON boundaries, strategy-based quiz behavior, adaptive retries, and measurable quality checks.

AI collaboration was strongest with narrow prompts and explicit validation. My process was to generate, review, test, inspect findings, revise defects, and rerun checks.

## Appendices

### Appendix A: AI Interaction Log

Detailed prompts, generated responses, corrections, outcomes, and lessons are recorded in `docs/ai_edit_log.md`.

### Appendix B: Code Statistics

- 18 pytest tests
- 96% overall source coverage
- 3 quiz strategies and 1 factory
- 2 supported JSON deck formats
- Passing Black, flake8, and mypy checks

### Appendix C: Additional Resources

- Python pytest and pytest-cov documentation
- Python argparse and JSON standard-library documentation
- Project design-pattern guide in `docs/design_patterns.md`
