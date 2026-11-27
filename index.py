from google import genai
from dotenv import load_dotenv
import os
import json
import requests

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key= api_key, http_options={"api_version": "v1beta"})


# function schema

weather_function = {
    "type": "function",
    "name": "get_current_temperature",
    "description": "Gets the current temperature for a given location.",
    "parameters": {
        "type": "object",
        "properties": {
            "location": {
                "type": "string",
                "description": "The city name, e.g. San Francisco",
            },
        },
        "required": ["location"],
    },
}

# function implementation
def get_current_temperature(location: str) -> str:
    geo_response = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={
            "name": location,
            "count": 1
        }
    )

    geo_data = geo_response.json()
    results = geo_data.get("results", [])

    if not results:
        return f"location not found {location}"

    place = results[0]

    weather_response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m"
        }
    )

    data = weather_response.json()
    temperature = data["current"]["temperature_2m"]

    return f"{location}: {temperature}°C"


def chat_agent():
    previous_interaction_id = None

    print("Chat with Gemini. Type 'exit' to quit.\n")

    while True:
        
        user_input = input("You: ")

        
        if user_input.lower() in ("exit", "quit"):
            print("Chat ended.")
            break

        print("\nSending message to Gemini...")
        interaction = client.interactions.create(
            model="gemini-2.5-flash",
            input=user_input,
            tools=[weather_function],
            previous_interaction_id=previous_interaction_id,
        )
        print("gemini response received.")

         # Check whether Gemini asked to call a function
        function_calls = [
            step for step in interaction.steps
            if step.type == "function_call"
        ]

        # gemini requested?, execute it 
        if function_calls:
            function_results = []

            for step in function_calls:
                function_name = step.name
                args = step.arguments

                print(f"\n[Tool called] {function_name}({args})")

                if function_name == "get_current_temperature":
                    result = get_current_temperature(**args)
                else:
                    result = "Unknown function requested"

                # Store the result 
                function_results.append(
                    {
                        "type": "function_result",
                        "name": function_name,
                        "call_id": step.id,
                        "result": [
                            {
                                "type": "text",
                                "text": json.dumps(result)
                            }
                        ],
                    }
                )

            # Send the function result back to Gemini
            interaction = client.interactions.create(
                model="gemini-2.5-flash",
                input=function_results,
                tools=[weather_function],
                previous_interaction_id=interaction.id,
            )

        # response from gemini
        print(f"\nGemini: {interaction.output_text}\n")

        # Remembering the previous interaction
        previous_interaction_id = interaction.id

if __name__ == "__main__":
    chat_agent()