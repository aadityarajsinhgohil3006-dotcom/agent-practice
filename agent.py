import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import SYSTEM_PROMPT
from tools import TOOLS

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("Missing GEMINI_API_KEY in .env")

client = genai.Client(api_key=api_key)

CONFIG = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,
    tools=list(TOOLS.values()),
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)


def run_agent(goal: str, max_steps: int = 6) -> str:
    contents = [types.Content(role="user", parts=[types.Part.from_text(text=goal)])]

    for step in range(1, max_steps + 1):
        print(f"\n--- Step {step} ---")
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config=CONFIG,
        )

        candidate = response.candidates[0]
        contents.append(candidate.content)

        function_calls = [
            part.function_call
            for part in (candidate.content.parts or [])
            if part.function_call
        ]

        if not function_calls:
            return response.text or "(No text returned)"

        fn_response_parts = []
        for fc in function_calls:
            args = dict(fc.args or {})
            print(f"Gemini called: {fc.name}({args})")

            tool = TOOLS.get(fc.name)
            if not tool:
                result = {"ok": False, "error": f"Unknown tool '{fc.name}'"}
            else:
                try:
                    result = tool(**args)
                except Exception as err:
                    result = {"ok": False, "error": str(err)}

            print(f"Tool returned: {result}")
            fn_response_parts.append(
                types.Part.from_function_response(name=fc.name, response=result)
            )

        contents.append(types.Content(role="user", parts=fn_response_parts))

    return "Stopped: reached max_steps without a final answer."


if __name__ == "__main__":
    print("\nFINAL ANSWER:", run_agent("Do you have a mouse in stock, and how much is it with 10% off?"))
    print("\nFINAL ANSWER:", run_agent("How much is a laptop with 20% off, and is it in stock?"))