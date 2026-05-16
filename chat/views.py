from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from .services import ask_gpt

@csrf_exempt  # разрешаем запросы без CSRF-токена (для тестов; в боевом режиме так не делают)
@require_http_methods(["POST"])
def chat_api(request):
    data = json.loads(request.body)
    question = data.get('message', '')
    if not question:
        return JsonResponse({'error': 'Пустой запрос'}, status=400)
    answer = ask_gpt(question)
    return JsonResponse({'answer': answer})