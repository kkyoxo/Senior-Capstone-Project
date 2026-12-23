# Nokia Snake — Student Project README

> ## AI Assistance Disclosure
>
> I used **DeepSeek AI** as an assistant throughout this project. It helped me develop the game concept, write and revise the Python/tkinter code, design the Nokia-style pixel interface, solve programming problems, and prepare this README. Some parts began as AI-generated drafts, which I reviewed, adjusted, and tested.
>
> I am disclosing this help clearly so my teacher can evaluate the project with full context. I am responsible for the final submission.

**Class 10 Programming Project**  
**Student Submission**  
**Platform:** Windows 10 / 11 (64-bit)  
**Language and GUI:** Python 3.12 with tkinter

---

## Revision After Teacher Feedback

My first submission was returned with the comment:

> **No Design Abstract Solid Pattern.**

I understood this feedback as four related problems: the program did not clearly demonstrate **software design**, **abstraction**, **SOLID principles**, or **design patterns**. The first version worked, but almost all of its behavior was inside one large `NokiaSnake` class. Game rules, tkinter drawing, timers, input handling, sound, state checks, and JSON saving were tightly coupled.

I have now refactored the project into a layered package. The gameplay and visual appearance are preserved, but the code is split into small modules with abstract interfaces, interchangeable implementations, explicit design patterns, and automated tests. This README has been updated to explain those changes.

The project has also been prepared for GitHub's browser uploader. The runtime is stored as one file, `runtime.zip`, and is unpacked automatically on first launch. The repository therefore contains about **23 files**, well below GitHub's 100-file upload limit. See section 2.1 for upload instructions.

---

## 1. Program Introduction

**Nokia Snake** is a desktop recreation of the classic Snake game from the Nokia 3310. The goal was not only to make a working Snake game, but to capture the look and feel of the original: a small green LCD, a Nokia-style phone body, blocky pixel graphics, simple controls, and a score that gradually becomes harder to beat.

The game includes:

- A start screen with complete playing instructions.
- Three difficulty levels: Classic, Fast, and Extreme.
- A countdown before each game.
- Snake movement with buffered turning.
- Fruit collection, snake growth, scoring, and level-based speed increases.
- A timed bonus star worth 50 points.
- Wall collision, self-collision, game-over screens, and instant restart.
- Pause and resume controls.
- Optional sound effects.
- A saved high score for each difficulty.
- A self-contained Windows package with no installation required.

The program now uses a layered design. `snake_game.py` is only the entry point. The rules are in `game/model.py`, the current screen mode is represented by state objects in `game/states.py`, the tkinter drawing is in `game/view.py`, and the controller that connects these parts is in `game/session.py`. The game uses only the Python standard library; no pygame, sprite sheets, or third-party packages are required.

![Nokia Snake start screen](preview.png)

## 2. How to Run the Game

1. If the project is inside a ZIP file, extract it completely first.
2. Double-click **`Play Snake.vbs`**.
3. The game opens directly with no console window.

If Windows or antivirus software blocks the `.vbs` file, double-click **`Play Snake.bat`** instead. The folder includes a portable Python runtime, so the teacher does not need to install Python.

On the first launch only, the launcher unpacks `runtime.zip` into a generated `runtime/` folder. This takes a few seconds. Later launches skip that step, and no network connection is needed.

> The in-game text is in Chinese. This README explains the controls and rules in English. A complete tutorial is also shown before the game starts.

### 2.1 Uploading to GitHub

The project is ready for GitHub's web uploader:

- There are **23 project files** (including `runtime.zip`, source files, tests, and this README). GitHub's browser uploader rejects large folders such as the old extracted Python runtime, which contained about 1,800 files.
- `runtime.zip` is a single file of about **14 MB**, below GitHub's 25 MB browser-upload limit.
- Do **not** upload the generated `runtime/` folder. It is listed in `.gitignore`, along with `snake_scores.json` and `__pycache__/`.
- In the browser, open the repository, choose **Add file → Upload files**, and drag in the contents of this project folder (or use GitHub Desktop / `git push`).

For a future `git push`, the included `.gitignore` prevents the generated runtime and local scores from being committed. Cloning or downloading the repository still works because `runtime.zip` is tracked.

---

## 3. The Four Project Questions

### Question 1: Give me an update on your project idea?

My project idea is to recreate the classic Nokia 3310 Snake game as a polished desktop program using Python and tkinter. I wanted the game to feel immediately familiar, so the design uses a green monochrome LCD, a Nokia-style phone frame, pixel lettering, simple keyboard controls, and a small score display.

The idea has developed beyond a basic Snake demo. The current version is a complete, playable game with a tutorial screen, three difficulty levels, a countdown, fruit and bonus items, increasing speed, pause and restart controls, sound effects, a game-over screen, and saved high scores.

After the first submission was returned for its design quality, I refactored the code. The game is no longer one large class: it is now a small layered package with abstract interfaces, state objects, strategies, a score repository, a sound adapter, and unit tests. The visual behavior and controls remain the same.

The final version is also packaged for submission. It includes a portable Python runtime, two Windows launchers, an icon, a screenshot, and this README.

### Question 2: What is the scope of your project idea for class 10?

For Class 10, the scope is intentionally limited to **one complete single-player desktop game** that can be finished, tested, and explained clearly by a student.

**In scope:**

- A 20 × 14 game grid with classic wall collision.
- A start screen that doubles as a tutorial.
- Three difficulty levels with different starting speeds.
- Snake movement with arrow keys or WASD.
- Fruit, growth, scoring, and level-based speed increases.
- A timed bonus star worth extra points.
- Pause, resume, restart, mute, and game-over states.
- A local high-score file for each difficulty.
- A layered design with abstractions and design patterns that are appropriate for the project size.
- A self-contained Windows package with a portable Python runtime.
- A clear README with controls, rules, and setup instructions.

**Out of scope:**

- Multiplayer or computer-controlled opponents.
- Online accounts, online leaderboards, or cloud saves.
- Mobile, web, or console versions.
- A level editor or user-created mazes.
- Third-party Python packages or external game engines.

The project is not intended to be a commercial game or a full game engine. The goal is to demonstrate a complete program with a clear structure, working gameplay, and a finished user experience.

### Question 3: What you want accomplished in week 3, in your project?

For Week 3, I wanted to turn the initial idea into a **complete and tested playable build**, not just a prototype with a moving snake.

My specific Week 3 goals were:

- Finish all core gameplay: movement, fruit, growth, collision, scoring, pause, restart, and game over.
- Add the Nokia-style start screen, tutorial, difficulty selection, and high-score display.
- Add the bonus star and level-based speed increase.
- Make the game visually consistent, including the phone body, LCD, pixel graphics, and icon.
- Package the game with a portable Python runtime so it can run without installation.
- Test the final folder and the ZIP package from a fresh extract.

**Status:** completed. After the teacher's feedback, I also completed a design-quality refactor and added automated tests, while preserving the finished gameplay.

### Question 4: How?

I approached the project in small iterations instead of trying to build everything at once.

1. **Plan the requirements.** I listed the essential features first: a moving snake, fruit, collision, scoring, restart, and a clear starting screen.
2. **Build a prototype.** I used tkinter's `Canvas` to test the grid, snake movement, food placement, keyboard input, and basic collision.
3. **Add the game systems.** I added the state machine, difficulty settings, speed levels, bonus stars, pause, sound, and high-score saving.
4. **Improve the interface.** I drew the Nokia phone body, green LCD, pixel font, snake, fruit, and star with Canvas shapes instead of relying on external image files.
5. **Test and fix.** I tested the game in each state and corrected issues with turning, collisions, food placement, bonus timing, and score saving.
6. **Package and verify.** I added the portable Python runtime and launchers, wrote this README, created the ZIP file, and tested the extracted copy.
7. **Refactor after feedback.** I separated rules, rendering, flow states, speed policies, score storage, and sound. I introduced abstract interfaces and added 23 automated tests to protect the behavior.

I worked step by step, testing the game after each major change. This made it easier to find problems early and keep the project within the Class 10 scope.

---

## 4. Program Design and Development Process

### 4.1 Inspiration and design goals

The main design reference was the Nokia 3310 version of Snake. I wanted to reproduce its most recognizable qualities rather than create a generic modern Snake game. The key visual goals were a small monochrome screen, a green LCD palette, a phone-shaped body, blocky pixels, and a simple status bar.

The gameplay goals were just as important: the rules needed to be easy to understand within seconds, but the game needed to become more challenging as the player continued.

### 4.2 Choosing Python and tkinter

I chose Python with tkinter because it is available with Python, is suitable for a 2D grid game, and does not require downloading a game engine. The `Canvas` widget allowed me to draw every part of the interface: the phone shell, screen, pixel letters, snake, fruit, star, and buttons.

The code is now split into a small `game` package instead of one file. The game does not depend on pygame, external sprite sheets, or audio files. The only optional image is the window icon, `snake.ico`; if it is missing, the code generates a fallback icon.

### 4.3 Reading the problem in the feedback

The phrase “No Design Abstract Solid Pattern” is not a single GoF pattern name. It pointed to missing design evidence:

- **Design:** the first version had one large class with several responsibilities.
- **Abstract:** there were no abstract base classes or interfaces separating contracts from implementations.
- **SOLID:** for example, changing storage or sound required editing the same class that also drew the screen.
- **Pattern:** the code contained a state machine and a strategy-like speed rule, but they were hidden in `if` statements rather than represented as reusable design elements.

The refactor was planned around those four gaps.

### 4.4 Screen and interaction design

The game is organized as a small state machine:

```text
Menu → Countdown → Playing ↔ Paused → Game Over
```

This structure keeps the interface predictable. The player always knows whether the game is waiting, running, paused, or finished, and the keyboard behaves differently in each state.

The menu also serves as the tutorial. Before starting, the player can read the goal, controls, scoring rules, bonus-star rule, and the rule that hitting a wall or the snake's own body ends the game. The difficulty can be changed from the menu, and the selected difficulty is used for the saved high score.

The state machine is now implemented with the **State pattern** in `game/states.py`, rather than long chains of `if self.state == ...` checks.

### 4.5 Gameplay design

The game uses a fixed grid of 20 columns and 14 rows. The snake moves one cell per tick. The tick interval becomes shorter as the player levels up, creating a smooth difficulty curve without changing the controls.

A buffered direction queue allows the player to make quick turns. It also rejects a direct 180° reversal, which prevents the snake from immediately running into itself when two keys are pressed too quickly.

Each fruit gives 10 points and increases the snake's length. Every four fruits raises the level, up to level 9. Every five fruits creates a bonus star worth 50 points, but the star disappears after a limited time. The high score is saved separately for each difficulty.

The speed calculation is now a **Strategy**: the model only knows the current level, while a `SpeedPolicy` implementation converts that level into a millisecond interval. The three named choices, Classic, Fast, and Extreme, are created through `SpeedPolicyFactory`.

### 4.6 From one class to a layered design

The original program had one class, `NokiaSnake`, of about 1,400 lines. It owned the snake, the tkinter canvas, timers, key bindings, score file, sound playback, drawing helpers, and menu text. That made the game easy to run but difficult to explain and extend.

In the refactored version:

- `game/model.py` contains the pure rules: movement, collision, fruit, bonus, score, and level.
- `game/view.py` contains only tkinter drawing and pointer-hit handling. It reads a frozen `ViewState` snapshot and does not change the game.
- `game/session.py` is the controller. It owns timers and coordinates the current state, model, view, score repository, and sound player.
- `game/states.py` contains one class for each screen mode.
- `game/policies.py` contains interchangeable speed strategies and their factory.
- `game/storage.py` handles JSON loading and saving behind a repository interface.
- `game/audio.py` adapts the Windows sound API to a small sound interface.
- `game/contracts.py` defines the abstract base classes used by the layers.
- `snake_game.py` is a very small entry point that creates the tkinter root and starts the controller.

The rules-only model does not import tkinter. This is important because it means the core logic can be tested quickly without opening a window.

### 4.7 Implementation details

The snake is stored as a `deque` of grid coordinates. On each tick, the model:

1. Reads the next queued direction.
2. Calculates the new head position.
3. Checks for wall and self-collision.
4. Moves the snake and handles growth.
5. Checks whether fruit or a bonus star was collected.
6. Updates the score and level.
7. Returns a small immutable `StepResult` object.

The controller then interprets the result: it shows a toast, plays a sound, changes the flow state if the game ended, redraws the view, and schedules the next tick.

The implementation also handles details that are easy to miss, such as allowing the head to enter the tail cell when the tail is about to move away, preventing food from spawning on the snake, and timing the bonus star correctly. These edge cases are covered by unit tests.

### 4.8 Visual design

The interface is drawn as a complete Nokia-style phone rather than only a game board. The phone body, speaker, soft keys, navigation key, and number keypad are all drawn with Canvas shapes. The LCD uses a limited green palette, faint scanlines, and custom 5 × 7 pixel lettering for the score display and titles.

The snake, fruit, star, and eyes are made from small rectangles, which keeps the image sharp and consistent at the chosen window size. The game uses a fixed layout so that the pixel graphics do not become blurred or distorted.

### 4.9 Testing and corrections

I tested the game from the start screen through game over. The game tests included changing difficulty, starting a new game, turning in all four directions, attempting a reverse turn, eating fruit, growing, leveling up, collecting a bonus star, letting the star expire, hitting the wall, biting the snake's own body, pausing, resuming, restarting, muting sound, and saving a high score.

After the refactor, I added automated tests:

- `tests/test_model.py` tests the pure rules.
- `tests/test_states.py` tests each State-pattern class with a fake context.
- `tests/test_abstractions.py` tests the speed strategies and JSON repository.

All 23 tests pass. I also launched the game from the bundled `runtime\pythonw.exe` and checked the menu, start, food collection, pause/resume, game over, and restart through the controller.

### 4.10 Packaging

To make the project easy to submit, the folder includes:

- The source entry point `snake_game.py` and the `game/` package.
- A `tests/` folder with automated tests.
- `runtime.zip` containing the portable Python 3.12.10 runtime with tkinter.
- `tools/launch.ps1`, which unpacks `runtime.zip` on first launch and starts the game.
- A launcher that runs without a console window.
- A second launcher for troubleshooting.
- An icon, a preview image, and this README.

The two launchers use relative paths, so the folder can be moved or extracted to another location as long as its internal structure is kept together.

---

## 5. Design Quality: Abstraction, SOLID, and Design Patterns

### 5.1 Architecture

```text
snake_game.py                 entry point
    |
    v
game/session.py               NokiaSnakeApp (controller + composition root)
    |
    +--> game/states.py       FlowState + Menu/Countdown/Playing/Paused/GameOver
    +--> game/model.py        GameModel (rules only)
    +--> game/view.py         SnakeView + frozen ViewState
    +--> game/policies.py     SpeedPolicyFactory -> LinearSpeedPolicy (Strategy)
    +--> game/contracts.py    SpeedPolicy, ScoreRepository, SoundPlayer
    +--> game/storage.py      JsonScoreRepository (Repository)
    +--> game/audio.py        WinsoundSoundPlayer / SilentSoundPlayer (Adapter)
```

The view does not call the model directly, and the model does not know about the view. The controller translates model events (`StepResult`) into view snapshots (`ViewState`) and UI effects.

### 5.2 Abstraction

The main abstractions are:

- `SpeedPolicy` in `game/contracts.py`: defines `key`, `label`, and `interval_ms(level)`.
- `ScoreRepository` in `game/contracts.py`: defines `load()` and `save(scores)`.
- `SoundPlayer` in `game/contracts.py`: defines how a sound pattern is played.
- `FlowState` in `game/states.py`: defines how a screen mode handles input and soft keys.
- `ViewState` and `StepResult`: frozen data objects that pass information between layers without exposing mutable objects.

These are real extension points, not decorative interfaces: tests provide fake repositories and fake flow contexts, and the controller accepts alternative repository and sound implementations through its constructor.

### 5.3 SOLID principles

| Principle | How it is demonstrated |
| --- | --- |
| **S — Single responsibility** | `GameModel` only applies rules. `SnakeView` only draws. `JsonScoreRepository` only handles score I/O. `WinsoundSoundPlayer` only adapts sound. `NokiaSnakeApp` only coordinates and schedules. Each state class handles one screen mode. |
| **O — Open/closed** | A new speed rule can be added as a `SpeedPolicy` implementation and registered in the factory without changing the model or view. A different score store or sound backend can replace the JSON/Windows implementations without rewriting the controller. |
| **L — Liskov substitution** | All speed-policy objects honour the same `interval_ms(level)` contract. Repository implementations return/persist the same score mapping. Sound implementations accept the same `play(pattern, enabled=...)` call. State objects all implement the same `FlowState` interface. |
| **I — Interface segregation** | There is no single “do everything” service interface. The code uses three small ports (`SpeedPolicy`, `ScoreRepository`, `SoundPlayer`) instead of forcing one class to implement unrelated methods. |
| **D — Dependency inversion** | `NokiaSnakeApp` receives `ScoreRepository` and `SoundPlayer` abstractions in its constructor, so high-level flow does not depend on concrete JSON or winsound code. `FlowState` depends on a small `SessionContext` protocol rather than the concrete controller. The model accepts an injected `random.Random` for deterministic tests. |

The concrete classes are created once at the composition root (`snake_game.py` / `NokiaSnakeApp`), which keeps dependency wiring in one place.

### 5.4 Design patterns used

| Pattern | Where it is used | Why it helps |
| --- | --- | --- |
| **State** | `game/states.py`: `MenuState`, `CountdownState`, `PlayingState`, `PausedState`, `GameOverState` | Each screen mode owns its input behavior and transitions. Adding a mode does not require another long `if/elif` block. |
| **Strategy** | `SpeedPolicy` + `LinearSpeedPolicy` instances | Difficulty and level-speed rules are interchangeable without changing the model or UI. |
| **Factory** | `SpeedPolicyFactory.create(key)` | The rest of the program requests a speed policy by name instead of building concrete policies everywhere. |
| **Repository** | `ScoreRepository` + `JsonScoreRepository` | The controller asks for a score mapping; JSON details are hidden and can be replaced in tests. |
| **Adapter** | `WinsoundSoundPlayer` around `winsound.Beep` | The game uses a simple sound interface while the platform API stays isolated. |
| **Null Object** | `SilentSoundPlayer` | A no-op sound player is a safe substitute on systems without winsound and in tests. |
| **Dependency Injection** | `NokiaSnakeApp(..., repository=..., sound=..., rng=...)` | Tests and future versions can supply different implementations without editing the controller. |
| **Value Object** | `StepResult`, `ViewState` (frozen dataclasses) | Information passed between layers cannot be changed accidentally. |

### 5.5 Before and after

| Before the feedback | After the refactor |
| --- | --- |
| One large `NokiaSnake` class | Controller, view, model, states, policies and adapters separated |
| Screen flow handled by strings and `if` chains | Explicit `FlowState` classes |
| Speed rule and JSON code inside the UI class | Strategy/Factory and Repository abstractions |
| No interfaces | `SpeedPolicy`, `ScoreRepository`, `SoundPlayer`, `FlowState` abstractions |
| No automated tests | 23 unit tests plus GUI/controller smoke testing |
| README described only features | README explains architecture, SOLID and patterns |

---

## 6. Controls

| Action | Key |
| --- | --- |
| Turn | Arrow keys or `W` `A` `S` `D` |
| Pause / Resume | `Space` or `P` |
| Restart | `R` |
| Back to the instructions | `Esc` |
| Toggle sound | `M`, or click the sound label on the start screen |
| Start game | `Enter`, or click the start button |

## 7. Game Rules

- Eat fruit to gain **10 points**. The snake grows and becomes faster.
- Every 4 fruits raises the level, up to level 9.
- Every 5 fruits creates a **★ bonus star** worth **50 points**. It disappears after a limited time.
- Hitting the wall or the snake's own body ends the run.
- A direct 180° turn is not allowed.
- The three difficulties are **Classic**, **Fast**, and **Extreme**. Each one has its own high score.

## 8. Folder Contents

| File / Folder | Description |
| --- | --- |
| `snake_game.py` | Entry point; starts the tkinter window and the controller |
| `game/contracts.py` | Abstract interfaces: `SpeedPolicy`, `ScoreRepository`, `SoundPlayer` |
| `game/model.py` | Pure Snake rules and game data |
| `game/states.py` | State-pattern screen flow classes |
| `game/policies.py` | Speed strategies and `SpeedPolicyFactory` |
| `game/storage.py` | JSON score repository |
| `game/audio.py` | Winsound adapter and silent sound player |
| `game/view.py` | tkinter Canvas rendering and `ViewState` snapshot |
| `game/session.py` | Controller, timers, composition root |
| `tests/` | Automated unit tests for rules, states, strategies, and storage |
| `tools/launch.ps1` | First-run runtime unpacker and game starter |
| `Play Snake.vbs` | Recommended launcher; starts the game without a console window |
| `Play Snake.bat` | Alternative launcher for troubleshooting |
| `runtime.zip` | Compressed portable Python 3.12.10 runtime (one GitHub-friendly file) |
| `runtime/` | Generated after the first launch; listed in `.gitignore` |
| `.gitignore` | Ignores the generated runtime, cache files, and personal scores |
| `snake.ico` | Application and window icon |
| `preview.png` | Start-screen screenshot |
| `README.md` | This project document |
| `snake_scores.json` | Created automatically after playing; stores high scores |

## 9. Running the Source Code and Tests

Launch the game once with `Play Snake.vbs` (or unpack `runtime.zip`) so the `runtime/` folder is created. After that, the bundled interpreter can run the game directly:

```text
runtime\python.exe -E -s -B snake_game.py
```

The game uses only the Python standard library. There are no third-party packages, no `pip install` step, and no network access.

From this project folder, the automated tests can be run with:

```text
runtime\python.exe -E -s -B -m unittest discover -v
```

On macOS or Linux, the same source can be run with a system Python 3 installation that includes tkinter:

```text
python3 snake_game.py
python3 -m unittest discover -v
```

The bundled `runtime/` folder is Windows-only; the source code itself is cross-platform.

## 10. Technical Summary

- **Language:** Python 3.12.10
- **GUI:** tkinter `Canvas`, custom-drawn at a fixed resolution
- **Architecture:** model, view, controller, flow states, ports and adapters
- **Rendering:** hand-drawn Nokia 3310 body, LCD scanlines, 5 × 7 pixel font, pixel snake, fruit, and star
- **Game loop:** `tkinter.Tk.after`, with speed increases by level
- **Input:** buffered direction queue, preventing direct 180° reversals and supporting quick turns
- **Collision:** wall and self-collision checks, including the moving tail case
- **Persistence:** JSON high-score repository, one score per difficulty
- **Audio:** optional `winsound` beeps on a background thread; muted with `M`
- **Tests:** 23 standard-library `unittest` tests
- **Dependencies:** none outside the Python standard library

## 11. Testing Checklist

- [x] All 23 automated unit tests pass.
- [x] Start screen appears with the full tutorial.
- [x] Difficulty changes with the keyboard and mouse.
- [x] Countdown ends and gameplay begins.
- [x] Arrow keys and WASD change direction.
- [x] Direct reverse input is ignored.
- [x] Fruit increases score and snake length.
- [x] Levels increase every four fruits.
- [x] Bonus star gives 50 points and expires.
- [x] Wall and self-collision end the game.
- [x] Pause, resume, restart, and return to menu work.
- [x] Sound can be muted.
- [x] High scores save and reload per difficulty.
- [x] The launcher starts the refactored game with the bundled runtime.
- [x] With no `runtime/` folder present, the first launch unpacks `runtime.zip` and starts correctly.
- [x] A second launch reuses the already extracted runtime.
- [x] README, preview image, launchers, source, and tests are present.

## 12. Limitations and Future Improvements

The project is deliberately a single-player desktop game. It does not include multiplayer, online leaderboards, or mobile support. The window uses a fixed layout to keep the pixel graphics sharp, so it is not designed for very small screens.

Possible future improvements include additional maze layouts, an English in-game language option, more sound effects, a settings menu, and more tests for the controller timer logic.

## 13. Runtime Notice

`runtime.zip` contains a trimmed copy of the official **Python 3.12.10** Windows distribution. Python is distributed under the Python Software Foundation License; the original `LICENSE.txt` is included inside the archive. The launcher extracts this archive into the generated `runtime/` folder on first use.

---

Thank you for reviewing my project.
