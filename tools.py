import json
import subprocess
import httpx2
import requests
import asyncio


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


bash_function ={
    "type" : "function",
    "name" : "bash",
    "description" : "executes the bash command entered in the current working directory and returns standard output and errors",
    "parameters" :{
        "type": "object",
        "properties"  : {
            "command" : {
                "type" : "string",
                "description" : "the bash command to execute."
            }
        },
        "requires" : ["command"],
    },
}


async def get_current_temperature(location):
    async with httpx2.AsyncClient(timeout=10) as http:
        geo_response = await http.get("https://geocoding-api.open-meteo.com/v1/search",
        params = {"name": location, "count" : 1 },
        timeout=10,

        )
        results = geo_response.json().get("results", [])
        if not results:
            return "location not found"

        place = results[0]

        weather_response = await http.get(
            "https://api.open-meteo.com/v1/forecast",
            params ={ 
                "latitude" : place["latitude"],
                "longitude" : place["longitude"],
                "current" : "temperature_2m",
            },
            timeout= 10,
        )

        temp = weather_response.json()["current"]["temperature_2m"]
        return f"{place.get('name', location)}: {temp}°C"


async def bash_execute(command:str, cwd:str):
    print(f"running command: {command}")

    try:
        result = subprocess.run(
            ["bash", "-lc", command],
            cwd = cwd,
            text = True,
            capture_output= True,
            check= True,
            timeout= 30
        )

        return {"stdout" : result.stdout}

    except Exception as e:
        return {
            "stdout" : "",
            "stderr" : f"Error while running command {str(e)}"
        }    


async def execute_tool(name, args, cwd):
    if name == "get_current_temperature":
        return await get_current_temperature(**args)
    if name == "bash":
        return await json.dumps(bash_execute(args["command"], cwd))
    return f"unknownTool: {name}"




