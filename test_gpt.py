import requests
import os
from dotenv import load_dotenv
import json

load_dotenv()

FOLDER_ID = os.getenv('FOLDER_ID')
API_KEY = os.getenv('API_KEY')

print("FOLDER_ID:", FOLDER_ID)
print("API_KEY (первые 10 символов):", API_KEY[:10] if API_KEY else "None")

if not FOLDER_ID or not API_KEY:
    print("Ошибка: не заданы переменные в .env")
    exit()

# Новый корректный URL для YandexGPT API
url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"

headers = {
    "Authorization": f"Api-Key {API_KEY}",
    "Content-Type": "application/json"
}

data = {
    "modelUri": f"gpt://{FOLDER_ID}/yandexgpt/latest",
    "completionOptions": {
        "stream": False,
        "temperature": 0.7,
        "maxTokens": "50"
    },
    "messages": [
        {"role": "system", "text": "Ты помощник ресторана."},
        {"role": "user", "text": "Скажи 'Привет, мир!'"}
    ]
}

try:
    response = requests.post(url, headers=headers, json=data)
    print("Статус код:", response.status_code)

    if response.status_code == 200:
        result = response.json()
        print("Ответ GPT:", result['result']['alternatives'][0]['message']['text'])
    else:
        print("Ошибка:", response.text)
except Exception as e:
    print("Ошибка при запросе:", e)