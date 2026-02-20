import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse

from config import MODEL_NAME
from prompts import SYSTEM_PROMPT

from functions.call_function import available_functions, call_function


class GeminiAgent:
    def __init__(self, api_key: str, model_id:str, system_instruction: str):
        self.client = genai.Client(api_key=api_key)
        self.model_id = model_id
        self.config = types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_instruction
        )
        self.history = []
    
    def run_prompt(self, user_text:str, verbose: bool = False):

        self.history = [types.Content(role="user", parts=[types.Part(text=user_text)])]

        for n in range(20):
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=self.history,
                config=self.config
                )
            if verbose:
                self._print_metadata(response)

            for candidates in response.candidates:
                self.history.append(candidates.content)

            result_text = self._handle_response(response, verbose)
            

            if not response.function_calls:
                print(result_text)
                break

            if n == 20:
                print(f"Model reached max iteration. Sorry")
                exit(1)


        

    def _handle_response(self, response, verbose):
        # function calls
        if response.function_calls:
            results = []
            for fc in response.function_calls:
                func_response = call_function(fc, verbose=verbose)

                if func_response.parts is None:
                    raise Exception(".parts list is empty")
                if func_response.parts[0].function_response is None:
                    raise Exception("fucntion response is empty")
                if func_response.parts[0].function_response.response is None:
                    raise Exception("function response.response is empty")
                
                self.history.append(types.Content(role="user", parts=func_response.parts))
                results.append(func_response.parts[0].function_response.response['result'])

            return results[0]
        
        # regualr 
        return response.text
    
    def _print_metadata(self, response):
        usage_metadata = response.usage_metadata
        print(f"[Internal] Prompt Tokens: {usage_metadata.prompt_token_count}")
        print(f"[Internal] Response Tokens: {usage_metadata.candidates_token_count}")
        
    


def main():
    #Load environment
    load_dotenv()

    #Setting up arguments for CLI
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt in string")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    user_prompt = args.user_prompt
    is_verbose = args.verbose

    #GETTING LLM API KEY 
    api_key = None
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Error: Gemini api_key is None")

    # Init and run
    agent = GeminiAgent(api_key, MODEL_NAME, SYSTEM_PROMPT)
    outputs = agent.run_prompt(user_prompt, is_verbose)
    # print(outputs)

    # for _ in range(5):
    #     agent.run_prompt(user_prompt, is_verbose)
    # for out in outputs:
    #     print(out)
        


if __name__ == "__main__":
    main()
