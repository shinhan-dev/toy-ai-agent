import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse

from config import MODEL_NAME
from prompts import system_prompt

from functions.call_function import available_functions, call_function

load_dotenv()
api_key = None
try:
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("api_key is None")
except RuntimeError as e:
    print(e)


parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt in string")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()


user_prompt = args.user_prompt

client = genai.Client(api_key=api_key)

messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

response = client.models.generate_content(
    model=MODEL_NAME,
    contents=messages,
    config=types.GenerateContentConfig(
        tools=[available_functions],
        system_instruction=system_prompt)
    )

try:
    if response.usage_metadata is None:
        raise RuntimeError("usage_metadata is None")
    
    prompt_tokens = response.usage_metadata.prompt_token_count
    response_tokens = response.usage_metadata.candidates_token_count

    if args.verbose is True:
        print(f"User prompt: {user_prompt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {response_tokens}")

    function_call_result = []

    if response.function_calls is not None:
        for function_call in response.function_calls:
            
            result = call_function(function_call, verbose=args.verbose)
            if result.parts is None:
                raise Exception(".parts list is empty")
            if result.parts[0].function_response is None:
                raise Exception("fucntion response is empty")
            if result.parts[0].function_response.response is None:
                raise Exception("function response.response is empty")
            
            function_call_result.append(result.parts[0])
            if args.verbose:
                print(f"-> {result.parts[0].function_response.response['result']}")
            else:
                print(result.parts[0].function_response.response['result'])
    else:
        print(f"Response:\n{response.text}")
except RuntimeError as e:
    print(e)
except Exception as e:
    print(e)
    

def main():
    pass



if __name__ == "__main__":
    main()
