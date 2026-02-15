import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse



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
    model='gemini-2.5-flash',
    contents=messages)

try:
    if response.usage_metadata is None:
        raise RuntimeError("usage_metadata is None")
except RuntimeError as e:
    print(e)
else:
    prompt_tokens = response.usage_metadata.prompt_token_count
    response_tokens = response.usage_metadata.candidates_token_count

    if args.verbose is True:
        print(f"User prompt: {user_prompt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {response_tokens}")
    print(f"Response:\n{response.text}")

def main():
    print("Hello from ai-toy!")



if __name__ == "__main__":
    main()
