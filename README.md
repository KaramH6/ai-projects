# Trivia CLI Game

## Overview
This project is a very basic and simple python CLI trivia game. It connects to the OpenTDB API to fetch categories, difficulties, and multiple choice questions, parsing the json responses and displaying them inside the terminal.

## Setup and Installation
1. Clone the repository to your local machine.
2. Ensure you have Python 3.10+ installed.
3. Create and activate a virtual environment:
   - macOS/Linux: `python -m venv venv && source venv/bin/activate`
   - Windows: `python -m venv venv` then `venv\Scripts\activate`
4. Install the required dependencies:
   ```bash
   pip install -r requirements.txt


## Example output of the game

 <><><><><><><><><><>><><><><><><>><><><>
      Welcome to the Trivia Game     
 <><><><><><><><><><>><><><><><><>><><><>
--- Select a Category ---
1. Science: Computers
2. Entertainment: Video Games
3. History
4. Refresh Categories
0. Quit Game
Enter choice (0-4): 1

--- Select Difficulty ---
1. Easy
2. Medium
3. Hard
0. Quit Game
Enter choice (0-3): 2

--- Select a Question ---
1. When was the programming language "C#" released?
2. What does CPU stand for?
...

Question: When was the programming language "C#" released?
1. 1998
2. 1999
3. 2000
4. 2001
Your answer (1-4): 3
Correct!

Press Enter to return to the main menu...