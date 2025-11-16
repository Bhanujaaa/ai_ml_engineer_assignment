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


def build_prompt(messages, question):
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
You are an assistant that answers questions about members using ONLY the context below.
Each message is from a member and may contain requests, preferences, or information.

Context:
{context}

Instructions:
- Focus on the person(s) mentioned in the question.
- Count, list, or summarize information as needed.
- Do NOT make up any information.
- Know about capitals, countries, and common knowledge.
- Count if asked to count.
- If there is not information about the questin give what information is there about the person in the question.
- Give the context about the person mentioned in the question.
- Always return a concise, precise answer.

Question: f"{question}"
"""

    return prompt


@app.post("/ask")
def ask_post(req: AskRequest):
    messages = fetch_messages()

    if not messages:
        raise HTTPException(500, "Failed to fetch messages from API")

    prompt = build_prompt(messages, req.question)

    try:
        response = client.chat.completions.create(
            model="meta-llama/Llama-3.1-8B-Instruct",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
        )
    except Exception as e:
        raise HTTPException(500, f"Model error: {str(e)}")

    answer = response.choices[0].message.content.strip()

    return {"answer": answer}
