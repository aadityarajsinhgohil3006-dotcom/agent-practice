import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key or api_key == "paste_your_real_key_here":
    raise SystemExit("Missing GEMINI_API_KEY in .env")

client = genai.Client(api_key=api_key)

STORE_PRICES = {
    "laptop": 1000,
    "mouse": 50,
    "keyboard": 120,
}


def get_price(item: str) -> dict:
    """Look up the price of an item in the store by its name."""
    item_key = item.lower().strip()
    if item_key not in STORE_PRICES:
        return {"ok": False, "error": f"Item '{item}' not found in store."}
    return {"ok": True, "item": item_key, "price": STORE_PRICES[item_key]}


def apply_discount(price: float, percent: float) -> dict:
    """Apply a percentage discount to a numeric price and return the final price."""
    if percent < 0 or percent > 100:
        return {"ok": False, "error": "Discount percent must be between 0 and 100."}
    final_price = round(price * (1 - percent / 100), 2)
    return {"ok": True, "final_price": final_price}


TOOLS = {
    "get_price": get_price,
    "apply_discount": apply_discount,
}

CONFIG = types.GenerateContentConfig(
    system_instruction=(
        "You are a helpful store assistant. Use the provided tools to check prices "
        "and calculate discounts. If a tool returns ok=False, explain the error clearly "
        "and do not guess a price."
    ),
    tools=[get_price, apply_discount],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)


def run_agent(goal: str, max_steps: int = 5) -> str:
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
    print("\nFINAL ANSWER:", run_agent("How much is a laptop with 20% off?"))
    print("\nFINAL ANSWER:", run_agent("How much is a phone with 15% off?"))