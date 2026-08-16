import os 
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import get_files_info , schema_get_files_info

load_dotenv()



def main():
    api_key = os.environ.get("GEMINI_API_KEY")

    client = genai.Client(api_key=api_key)

    if len(sys.argv) < 2:
        print("I need a prompt")
        sys.exit(1)
    verbose_flag = False
    if len(sys.argv) == 3 and sys.argv[2] == "--verbose":
        verbose_flag = True  
    print("args", sys.argv)




    prompt = sys.argv[1] # cli arg input        




    system_prompt = """
                You are a helpful AI coding agent.

                When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

                - List files and directories

                All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
    """


    messages = [
        types.Content(role="user", parts=[types.Part(text=prompt)])
    ]

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
        ]
    )


    # print(f"Available function: {available_functions}")
    config = types.GenerateContentConfig(
        tools=[available_functions],
        system_instruction=system_prompt,
    )


    # print(f"Config: {config}")

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=messages,
        config=config,
    )



    # print(f"Response: {response}")

        
    if verbose_flag:
        print(f"User prompt: {prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")


    if response.function_calls:
        for function_call_part in response.function_calls:
            print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:    
        print(response.text)

    if response is None or response.usage_metadata is None:
        print("response is malfunctioned")
        return





main()