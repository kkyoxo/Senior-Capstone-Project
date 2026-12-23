"""Core package for Nokia Snake.

The package is split into small layers:

* ``model``      - pure game rules, with no tkinter dependency
* ``states``     - State-pattern objects for the screen flow
* ``policies``   - interchangeable difficulty/speed strategies
* ``storage``    - Repository-pattern persistence for high scores
* ``audio``      - adapter around the platform sound API
* ``view``       - tkinter rendering only
* ``session``    - controller that connects the layers
"""

