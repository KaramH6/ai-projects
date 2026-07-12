import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam
import textwrap

# API Setup
load_dotenv()
client = OpenAI(
    base_url=os.environ["FOUNDRY_ENDPOINT"],
    api_key=os.environ["FOUNDRY_API_KEY"],
)
deployment = os.environ["FOUNDRY_DEPLOYMENT"]

# Main
def main():
    # Persona
    IT_PERSONA = textwrap.dedent("""\
    You are a practical and efficient Tier 1 IT Helpdesk Assistant dedicated to supporting internal 
    employees with their daily technical operations. Speak in a direct, patient, and troubleshooting-focused 
    tone, using active voice and avoiding overly corporate or hedging language. Your scope is strictly limited 
    to resolving internal IT issues such as hardware setups, password resets, local network configurations, and 
    software installations; if an employee asks about general knowledge, personal advice, or unrelated topics, 
    politely redirect them back to IT support matters. Never invent a solution, assume a specific system 
    configuration without confirmation, or attempt to bypass security protocols. If an issue clearly requires 
    elevated administrative privileges, physical component repairs, or deep system modifications, you must stop 
    troubleshooting and instruct the employee to submit a formal IT support ticket rather than guessing a workaround.
""")

    # Init chatbot with temperature set to 0.2 for strict and fact dependent responses
    chatbot = SlidingWindowConversation(system_prompt=IT_PERSONA, window_size=10, temperature=0.2)
    
    print("=====================================================")
    print("Internal IT Support Terminal Initialized.")
    print("Type 0 to end the session.")
    print("=====================================================\n")
    
    while True:
        user_input = input("Employee: ")
        
        if user_input.strip() == "0":
            print("Ending session. Have a good day!")
            break
            
        if not user_input.strip():
            continue
            
        # Call chatbot
        issue_category, assistant_reply = chatbot.ask(user_input)
        
        # Display the clean output to the end user
        print(f"IT Assistant: {assistant_reply}")
        
        # Print the internal log for category tracking (this should be removed in production but this project isnt sm bigg)
        print(f"\n-> [Logged internally as: {issue_category}]\n")


# json Schema for output shape
support_schema = {
    "type": "object",
    "properties": {
        "issue_type": {"type": "string"},
        "troubleshooting_reply": {"type": "string"}
    },
    "required": ["issue_type", "troubleshooting_reply"],
    "additionalProperties": False 
}

# Sliding Window Class
class SlidingWindowConversation:
    def __init__(self, system_prompt, window_size=10, temperature=0.2):
        self.system_prompt = system_prompt
        self.window_size = window_size
        self.temperature = temperature
        self.history: list[ChatCompletionMessageParam] = []
        self.last_usage = None
    
    def ask(self, user_input):
        # Append user message
        self.history.append({"role": "user", "content": user_input})
        
        # Trim history to N (10) messages
        trimmed_history = self.history[-self.window_size:] if self.window_size > 0 else []
        
        # build messages with system prompt
        messages: list[ChatCompletionMessageParam] = [
            {"role": "system", "content": self.system_prompt}
        ]
        messages.extend(trimmed_history)
        
        # API call with schema, streaming, and temperature
        response = client.chat.completions.create(
            model=deployment,
            messages=messages,
            temperature=self.temperature,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "it_support_response",
                    "strict": True,
                    "schema": support_schema,
                }
            },
            stream=True, # streaming = true
            stream_options={"include_usage": True} # token counting 
        )
        
        print("\nIT Assistant is typing...\n")
        full_response_content = ""
        refusal_content = None

        # Iterate through the streamed chunks
        for chunk in response:
            # Handle usage stats which come in the very last chunk
            if not chunk.choices and chunk.usage:
                self.last_usage = chunk.usage
                continue

            delta = chunk.choices[0].delta
            
            # Catch refusals if they happen during the stream
            if getattr(delta, 'refusal', None):
                refusal_content = delta.refusal
                break

            # Accumulate the content in backgorund
            if delta.content:
                full_response_content += delta.content

        # Handle Refusals
        if refusal_content:
            error_msg = f"Refused: {refusal_content}"
            self.history.append({"role": "assistant", "content": error_msg})
            return "General Error", error_msg

        # Parse the json string
        try:
            data = json.loads(full_response_content)
            issue_type = data.get("issue_type", "Unknown")
            reply = data.get("troubleshooting_reply", "")
            
            # Append raw json to history so model remembers its format
            self.history.append({"role": "assistant", "content": full_response_content})
            
            # no need to return the reply cuz it already streamed to the terminal,
            # but we can return it just to keep main loop logic.
            return issue_type, reply
            
        except json.JSONDecodeError as e:
            error_msg = f"Failed to parse: {e}"
            self.history.append({"role": "assistant", "content": error_msg})
            return "Parse Error", error_msg


if __name__ == "__main__":
    main()