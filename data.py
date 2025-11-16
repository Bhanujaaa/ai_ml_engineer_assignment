import os
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from openai import OpenAI
import dotenv

dotenv.load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN")
if not HF_TOKEN:
    raise RuntimeError("HF_TOKEN environment variable must be set")

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN,
)

app = FastAPI(title="Member QA API")

MESSAGES_API = "https://november7-730026606190.europe-west1.run.app/messages"


class AskRequest(BaseModel):
    question: str


def fetch_messages():
    try:
        resp = requests.get(MESSAGES_API, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        print(data)
    except Exception as e:
        print(f"Error fetching messages: {e}")
        return []

    items = data.get("items", [])
    return [
        {"name": m.get("user_name", "Unknown"), "text": m.get("message", "")}
        for m in items if isinstance(m, dict)
    ]


def build_prompt(messages):
    """
    Build a clear, structured prompt for the LLM so it can:
    - find information about a person
    - count, list, or summarize their preferences
    - answer the question using ONLY the context
    """

    # Group messages by user
    user_dict = {}
    for m in messages:
        name = m["name"]
        text = m["text"]
        if name not in user_dict:
            user_dict[name] = []
        user_dict[name].append(text)

    # Format context clearly
    context_lines = []
    for user, texts in user_dict.items():
        context_lines.append(f"{user}:")
        for t in texts:
            context_lines.append(f"- {t}")
        context_lines.append("")  # blank line between users

    context = "\n".join(context_lines)

    # Final prompt
    prompt = f"""
You are a data analyst assistant. 
You are given a dataset consisting of messages from different members. 
Each message contains a member's name and a text message describing their requests, preferences, or other information.

Your tasks:

1. Identify anomalies or inconsistencies in the dataset.
   - Duplicated messages or repeated requests - Just give count of duplicates.
   - Missing information (e.g., questions cannot be answered from the messages)- Just give count of missing information.
   - Inconsistent formatting (phone numbers, names, dates, etc.) - Just give count of inconsistencies.
2. Identify patterns in member behavior.
   - Frequent types of requests (travel, restaurants, cars, bookings, etc.).
   - Any interesting insights about member preferences.
3. Summarize your findings clearly and concisely, in a readable format.

Dataset:
use the messages below as your dataset.


Provide the insights as a numbered list or structured text. Do NOT make up any facts that are not in the dataset.

Context:
{context}
"""

    return prompt


def ask_post():
    messages = fetch_messages()

    if not messages:
        raise HTTPException(500, "Failed to fetch messages from API")

    prompt = build_prompt(messages)

    try:
        response = client.chat.completions.create(
            model="meta-llama/Llama-3.1-8B-Instruct",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
        )
    except Exception as e:
        raise HTTPException(500, f"Model error: {str(e)}")

    answer = response.choices[0].message.content.strip()
    print(answer)
    return {"answer": answer}

ask_post()