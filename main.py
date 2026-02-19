import os
import argparse

from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_functions import available_functions, call_function

def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if None == api_key:
        raise RuntimeError("API key not found")

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    client = genai.Client(api_key=api_key)

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")

    generate_content(client, messages, args.verbose)


def generate_content(client, messages, verbose):
    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                tools=[available_functions]
            ),
        )

        if not response.usage_metadata:
            raise RuntimeError("API request failed")

        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if verbose:
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        if not response.function_calls:
            print(response.text)
            return

        for call in response.function_calls:
            function_call_result = call_function(call)
            results = []

            if (
                not function_call_result.parts
                or not function_call_result.parts[0].function_response
                or not function_call_result.parts[0].function_response.response
            ):
                raise Exception("Error: function response was empty")
            if verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")

            results.append(function_call_result.parts[0])
            messages.append(types.Content(role="user", parts=results))

    if response.function_calls:
        print("20 iterations reached with no final response")
        exit(1)

if __name__ == "__main__":
    main()
