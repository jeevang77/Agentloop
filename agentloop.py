from config import client,model
from tools import bash_function, execute_tool, weather_function
import json
import os
import asyncio

async def chat_agent(work_dir: str = "."):
    abs_cwd = os.path.abspath(work_dir)
    previous_interaction_id = None
    tools = [weather_function, bash_function]

    print(f"Agent Doom. Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ")
        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit"):
            print("Chat ended.")
            break
        print("sending query to Gemini...")
        interaction = await client.aio.interactions.create(
            model=model,
            input=user_input,
            tools=tools,
            previous_interaction_id=previous_interaction_id,
        )

        # Inner agent loop:
        while True:
            function_calls = [
                step for step in interaction.steps if step.type == "function_call"
            ]
            if not function_calls:
                break

            function_results = []
            for step in function_calls:
                args = step.arguments if isinstance(step.arguments, dict) else json.loads(step.arguments)
                print(f"\n[Tool called] {step.name}({args})")
                tool_output = await execute_tool(step.name, args, abs_cwd)

                function_results.append(
                    {
                        "type": "function_result",
                        "name": step.name,
                        "call_id": step.id,
                        "result": [{"type": "text", "text": tool_output}],
                    }
                )

            interaction = await client.aio.interactions.create(
                model=model,
                input=function_results,
                tools=tools,
                previous_interaction_id=interaction.id,
            )

        print(f"\nGemini: {interaction.output_text}\n")
        previous_interaction_id = interaction.id


if __name__ == "__main__":
    asyncio.run(chat_agent())    