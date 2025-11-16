import requests

url = "https://ai-ml-engineer-assignment.onrender.com/ask"
data = {"question": "What are Amira’s favorite restaurants?"}

resp = requests.post(url, json=data)
print(resp.json())
