import requests
from django.conf import settings
from core.models import Dish


def get_restaurant_context():
    """
    Собирает информацию о ресторане и меню (цены, скидки, адрес, часы работы).
    Возвращает текст, который будет передан нейросети как контекст.
    """

    address = "ул. Карла Маркса, 72, Казань"
    hours = "Вс-чт 10:00-00:00; Пт-сб 10:00-02:00"
    phone = "+7 (987) 123-45-67"
    email = "farfaletta@yandex.com"
    contacts = f"""
    Адрес ресторана: {address}
    Часы работы: {hours}
    Телефон: {phone}
    Email: {email}
    """

    # ---- Блюда из базы данных (только доступные) ----
    dishes = Dish.available.select_related('category').order_by('category__name', 'name')[:50]
    menu_text = "Меню:\n"
    for dish in dishes:
        # Проверяем, есть ли скидка
        if hasattr(dish, 'discount') and dish.discount and dish.discount.percent > 0:
            price = dish.discounted_price()
            menu_text += f"{dish.name}: {price:.2f} ₽ (было {dish.price:.2f} ₽, скидка {dish.discount.percent}%)\n"
        else:
            menu_text += f"{dish.name}: {dish.price:.2f} ₽\n"
    if len(menu_text) > 3000:
        menu_text = menu_text[:3000] + "...\n(показаны не все блюда)"

    return contacts + "\n" + menu_text


def ask_gpt(question):
    """
    Отправляет вопрос в YandexGPT вместе с контекстом (меню, адрес, контакты).
    Возвращает осмысленный ответ, основанный на реальных данных.
    """
    context = get_restaurant_context()

    system_prompt = (
        "Ты — ассистент ресторана итальянской кухни FARFALETTA.\n"
        "Ниже приведены точные данные о ресторане и актуальном меню с ценами.\n"
        "Отвечай на вопросы пользователя, строго используя ТОЛЬКО эту информацию.\n"
        "Если пользователь спрашивает о цене блюда или его наличии — бери цену из меню.\n"
        "Если спрашивает адрес, часы работы или телефон — отвечай из данных ресторана.\n"
        "Если вопрос не касается ресторана (например, погода, политика) — вежливо скажи, "
        "что ты помогаешь только с вопросами о ресторане FARFALETTA и его меню.\n\n"
        f"Данные ресторана:\n{context}"
    )

    url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
    headers = {
        "Authorization": f"Api-Key {settings.API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "modelUri": f"gpt://{settings.FOLDER_ID}/yandexgpt/latest",
        "completionOptions": {
            "stream": False,
            "temperature": 0.7,
            "maxTokens": "500"
        },
        "messages": [
            {"role": "system", "text": system_prompt},
            {"role": "user", "text": question}
        ]
    }

    try:
        response = requests.post(url, headers=headers, json=data)
        if response.status_code == 200:
            result = response.json()
            return result['result']['alternatives'][0]['message']['text']
        else:
            print(f"Ошибка API YandexGPT: {response.status_code} - {response.text}")
            return "Извините, сейчас не могу ответить. Попробуйте позже."
    except Exception as e:
        print(f"Исключение при запросе к YandexGPT: {e}")
        return "Извините, произошла ошибка. Попробуйте ещё раз."