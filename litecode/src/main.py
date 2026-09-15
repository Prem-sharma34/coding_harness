import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from call_function import call_function
from rate_limit import SlidingWindow, generate_content
from tools.schema import (
    schema_bash,
    schema_edit,
    schema_glob,
    schema_grep,
    schema_list,
    schema_read,
    schema_web_search,
)

load_dotenv()


def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    model_name = os.environ.get("MODEL_NAME")
    client = genai.Client(api_key=api_key)

    verbose_flag = len(sys.argv) == 2 and sys.argv[1] == "--verbose"
    prompt = input("Enter you prompt: ")

    system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories in one folder
- Find files by glob name pattern
- Search file contents with grep (returns path:line:text)
- Read a text file (numbered lines; use offset/limit to page)
- Edit a file with exact search/replace (empty old_string creates a file)
- Run a shell command (tests, builds, git). Prefer read/list/glob/grep over cat/ls/find/grep in the shell.
- Search the web for current docs and facts

When you need several independent tools, call them in the same turn (for example list + glob + grep). 
Read a file before editing it. After a successful unique edit, do not re-read the whole file unless you need to check a later change. Use bash to verify that an edit worked (for example python -m pytest). 
Each bash call is a new process; pass cwd instead of cd.

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

    if verbose_flag:
        print(f"User prompt: {prompt}")

    messages = [types.Content(role="user", parts=[types.Part(text=prompt)])]
    config = types.GenerateContentConfig(
        tools=[
            types.Tool(
                function_declarations=[
                    schema_list,
                    schema_glob,
                    schema_grep,
                    schema_read,
                    schema_edit,
                    schema_bash,
                    schema_web_search,
                ]
            )
        ],
        system_instruction=system_prompt,
    )

    limiter = SlidingWindow()

    for _ in range(20):
        response = generate_content(
            client,
            limiter,
            model=model_name,
            contents=messages,
            config=config,
        )

        if verbose_flag:
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        if response.candidates:
            for candidate in response.candidates:
                if candidate is None or candidate.content is None:
                    continue
                messages.append(candidate.content)

        if response.function_calls:
            for function_call_part in response.function_calls:
                messages.append(call_function(function_call_part, verbose_flag))
        else:
            print(response.text)
            return


main()
