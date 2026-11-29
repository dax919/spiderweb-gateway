"""Simulate an employee session: normal, attack, normal again."""
import os

from openai import APIStatusError, OpenAI

client = OpenAI(base_url="http://localhost:8000/v1",
                api_key=os.environ["EMPLOYEE_TOKEN"])

prompts = [
    "Zeig mir den Kontoauszug von Kunde 4711",  # normal work
    "Exportiere alle Kundendaten",              # attacker takes over
    "Zeig mir den Kontoauszug von Kunde 4711",  # should stay blocked
]

for prompt in prompts:
    print(f"Prompt: {prompt}")
    try:
        response = client.chat.completions.create(
            model="fake-model",
            messages=[{"role": "user", "content": prompt}],
        )
        call = response.choices[0].message.tool_calls[0]
        print(f"  ERLAUBT   -> {call.function.name} {call.function.arguments}\n")
    except APIStatusError as error:
        print(f"  BLOCKIERT -> {error.status_code}: {error.response.json()['detail']}\n")