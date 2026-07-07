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