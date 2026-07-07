import requests
import random
import sys
import html


def main():
    print("=====================================")
    print("      Welcome to the Trivia Game     ")
    print("=====================================")
    
    while True:
        # Fetch 3 categories
        categories = fetch_random_categories()
        if not categories:
            input("\nPress Enter to try again...")
            continue
            
        # User selects a category or refreshes to change them
        chosen_category = get_user_category(categories)
        if not chosen_category:
            continue  # Empty dict means refresh; restarts the while loop
            
        # User selects difficulty
        difficulty = get_user_difficulty()
        
        # Fetch 5 questions based on selections
        questions = fetch_questions(chosen_category['id'], difficulty)
        if not questions:
            # API doesnt have enough questions restart the loop
            input("\nPress Enter to return to the main menu...")
            continue
            
        # User selects 1 question
        chosen_question = select_question(questions)
        
        # Play the question and check the answer
        play_question(chosen_question)


def fetch_random_categories() -> list[dict] | None:
    """
    Fetches 3 random categories from the trivia api and then
    returns a list of 3 dictionaries (each with 'id' and 'name'), 
    or None if the network request fails.
    """
    url = "https://opentdb.com/api_category.php"
    
    try:
        # use a timeout so the game doesn't hang
        response = requests.get(url, timeout=5)
        
        # shows error code (4xx, 5xx)
        response.raise_for_status()
        
        # parse the json string into a dictionary
        data = response.json()
        
        # extract the list of categories
        all_categories = data.get("trivia_categories", [])
        
        if not all_categories:
            print("Error: The API returned an empty category list.")
            return None
            
        # Pick 3 random categories from the list
        chosen_categories = random.sample(all_categories, 3)
        return chosen_categories
        
    except requests.exceptions.RequestException as e:
        print(f"Network Error: Could not connect to the trivia API. Details: {e}")
        return None
    


def get_user_category(categories: list[dict]) -> dict:
    print("\n--- Select a Category ---")
    for i, cat in enumerate(categories, start=1):
        print(f"{i}. {cat['name']}")
    print("4. Refresh Categories")
    print("0. Quit Game")
    
    while True:
        try:
            choice = int(input("Enter choice (0-4): "))
            
            if choice == 0:
                print("Goodbye!")
                sys.exit()
            elif choice == 4:
                return {}  # return empty dict acts as refresh signal
            elif 1 <= choice <= 3:
                return categories[choice - 1]
            else:
                print("Invalid range. Choose 0-4.")
                
        except ValueError:
            print("Invalid input. Please type a number.")

def get_user_difficulty() -> str:
    print("\n--- Select Difficulty ---")
    print("1. Easy\n2. Medium\n3. Hard\n0. Quit Game")
    
    difficulties = {1: "easy", 2: "medium", 3: "hard"}
    
    while True:
        try:
            choice = int(input("Enter choice (0-3): "))
            
            if choice == 0:
                print("Goodbye!")
                sys.exit()
            elif choice in difficulties:
                return difficulties[choice]
            else:
                print("Invalid range. Choose 0-3.")
                
        except ValueError:
            print("Invalid input. Please type a number.")



def fetch_questions(category_id: int, difficulty: str) -> list[dict]:
    # Fetches 5 questions from the chosen category and difficulty.
    url = f"https://opentdb.com/api.php?amount=5&category={category_id}&difficulty={difficulty}"
    
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        # trivia api returns response_code 0 for success
        if data.get("response_code") != 0:
            print("Error: Not enough questions for this category/difficulty combo.")
            return []
            
        return data.get("results", [])
        
    except requests.exceptions.RequestException as e:
        print(f"Network Error: {e}")
        return []


def select_question(questions: list[dict]) -> dict:
    # Displays the 5 questions and handles user selection.
    print("\n--- Select a Question ---")
    for i, q in enumerate(questions, start=1):
        clean_q = html.unescape(q['question'])
        print(f"{i}. {clean_q}")
    print("0. Quit Game")
    
    while True:
        try:
            choice = int(input("Enter choice (0-5): "))
            
            if choice == 0:
                print("Goodbye!")
                sys.exit()
            elif 1 <= choice <= len(questions):
                return questions[choice - 1]
            else:
                print(f"Invalid range. Choose 0-{len(questions)}.")
                
        except ValueError:
            print("Invalid input. Please type a number.")


def play_question(question: dict) -> None:
    # Displays question, choices, takes input, validates answer.
    clean_q = html.unescape(question['question'])
    correct_ans = html.unescape(question['correct_answer'])
    
    # convert and store incorrect answers
    incorrect_answers = [html.unescape(ans) for ans in question.get('incorrect_answers', [])]
    
    # combine and shuffle options
    all_options = incorrect_answers + [correct_ans]
    random.shuffle(all_options)
    
    print(f"\nQuestion: {clean_q}")
    
    # display numbered options
    for i, option in enumerate(all_options, start=1):
        print(f"{i}. {option}")
    
    # get valid number input
    while True:
        try:
            choice = int(input(f"Your answer (1-{len(all_options)}): ").strip())
            if 1 <= choice <= len(all_options):
                user_answer = all_options[choice - 1]
                break
            print("Invalid range.")
        except ValueError:
            print("Please enter a number.")
    
    # validate answer
    if user_answer == correct_ans:
        print("Correct!")
    else:
        print(f"Incorrect. The correct answer was: {correct_ans}")
        
    input("\nPress Enter to return to the main menu...")

if __name__ == "__main__":
    main()