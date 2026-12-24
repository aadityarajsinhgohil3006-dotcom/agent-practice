# 1. TOOLS (regular Python functions = the agent's "hands")
STORE_PRICES = {
    "laptop": 1000,
    "mouse": 50,
    "keyboard": 120,
}


def get_price(item):
    if item not in STORE_PRICES:
        raise ValueError(f"Item '{item}' not found in store.")
    return STORE_PRICES[item]


def apply_discount(price, percent):
    return price * (1 - percent / 100)


# Registry mapping tool names -> actual Python functions
TOOLS = {
    "get_price": get_price,
    "apply_discount": apply_discount,
}


# 2. THE BRAIN (simulated LLM)
# In a real app, this ONE function calls Claude / Gemini / OpenAI.
# It always returns a structured decision: either call a tool OR give a final answer.
def think(goal, history):
    if history:
        last_result = history[-1]["result"]
        if isinstance(last_result, str) and last_result.startswith("Error:"):
            return {
                "action": "final",
                "answer": f"Sorry, I couldn't complete that. {last_result}",
            }


    if len(history) == 0:
        return {
            "action": "tool",
            "name": "get_price",
            "args": {"item": "phone"},
        }
    elif len(history) == 1:
        price = history[0]["result"]
        return {
            "action": "tool",
            "name": "apply_discount",
            "args": {"price": price, "percent": 20},
        }
    else:
        final_price = history[1]["result"]
        return {
            "action": "final",
            "answer": f"The laptop costs ${final_price:.2f} after a 20% discount.",
        }


# 3. THE AGENT LOOP (Think -> Tool -> Observe -> Repeat)
def run_agent(goal, max_steps=5):
    history = []  # 4. MEMORY / STATE

    for step in range(1, max_steps + 1):
        print(f"\n--- Step {step} ---")
        decision = think(goal, history)
        print("Brain decided:", decision)

        if decision["action"] == "final":
            return decision["answer"]

        tool_name = decision["name"]
        tool_args = decision["args"]

        if tool_name not in TOOLS:
            result = f"Error: unknown tool '{tool_name}'"
        else:
            try:
                result = TOOLS[tool_name](**tool_args)
            except Exception as err:
                result = f"Error: {err}"

        print(f"Tool '{tool_name}' returned:", result)

        history.append({
            "tool": tool_name,
            "args": tool_args,
            "result": result,
        })

    return "Stopped: reached max_steps without a final answer."


if __name__ == "__main__":
    answer = run_agent("How much is a laptop with 20% off?")
    print("\nFINAL ANSWER:", answer)