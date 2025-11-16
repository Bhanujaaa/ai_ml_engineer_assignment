import requests

url = "http://127.0.0.1:8000/ask"
data = {"question": "What are Amira’s favorite restaurants?"}

resp = requests.post(url, json=data)
print(resp.json())
