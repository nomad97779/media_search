# Quick Start Guide

## 🚀 5-минутный запуск

### Шаг 1: Установка Docker Desktop

1. Скачай Docker Desktop для Windows: https://www.docker.com/products/docker-desktop
2. Установи и запусти Docker Desktop
3. Дождись полной загрузки (иконка Docker в трее станет зелёной)

### Шаг 2: Получение API ключей

Тебе нужны API ключи хотя бы от одного сервиса (рекомендую начать с Pexels):

**Pexels** (самый простой, без ограничений):
1. Зайди на https://www.pexels.com/api/
2. Нажми "Get Started"
3. Зарегистрируйся (можно через Google)
4. Скопируй свой API Key

**Pixabay** (тоже простой):
1. Зайди на https://pixabay.com/api/docs/
2. Зарегистрируйся
3. Получи API Key

### Шаг 3: Настройка проекта

1. Распакуй проект в любую папку (например, `C:\Projects\smart-media-search`)
2. Открой командную строку в папке проекта:
   ```
   cd C:\Projects\smart-media-search
   ```
3. Запусти setup:
   ```
   scripts\setup.bat
   ```

### Шаг 4: Добавь API ключи

Открой файл `config\config.json` в любом текстовом редакторе и замени `YOUR_PEXELS_API_KEY` на свой ключ:

```json
{
  "providers": {
    "pexels": {
      "enabled": true,
      "api_key": "ВАШ_КЛЮЧ_ЗДЕСЬ",
      ...
    }
  }
}
```

Сохрани файл.

### Шаг 5: Запуск

```
scripts\start.bat
```

Подожди 30 секунд пока всё запустится.

### Шаг 6: Проверка

Открой браузер и перейди на http://localhost:8000/docs

Попробуй сделать запрос:
1. Нажми на `/api/search`
2. Нажми "Try it out"
3. Введи запрос:
   ```json
   {
     "query": "рыбалка в горах",
     "max_results": 10
   }
   ```
4. Нажми "Execute"

Ты должен увидеть результаты поиска!

## 🎯 Примеры запросов

### Через браузер (API Docs)

http://localhost:8000/docs - открой и экспериментируй

### Через curl

```bash
curl -X POST "http://localhost:8000/api/search" ^
  -H "Content-Type: application/json" ^
  -d "{\"query\": \"закат на море\", \"max_results\": 5}"
```

### Через Python

```python
import requests

response = requests.post(
    'http://localhost:8000/api/search',
    json={
        'query': 'эпическая музыка',
        'content_types': ['audio'],
        'max_results': 10
    }
)

results = response.json()
for item in results['results']:
    print(f"{item['title']}: {item['url']}")
```

## 🔧 Частые проблемы

### Docker не запускается
- Убедись что Docker Desktop запущен (зелёная иконка в трее)
- Перезапусти Docker Desktop
- Перезагрузи компьютер

### API возвращает пустые результаты
- Проверь что API ключи правильно указаны в `config\config.json`
- Проверь что провайдер включен (`"enabled": true`)
- Проверь статус: http://localhost:8000/health

### phi3 модель не загружается
```bash
docker exec sms_ollama ollama pull phi3:mini
```

### Хочу остановить систему
```
scripts\stop.bat
```

### Хочу посмотреть логи
```
scripts\logs.bat
```

или

```bash
docker-compose logs -f smart_media_search
```

## 📱 Использование с разных машин

### На домашнем ПК

1. Настрой проект как описано выше
2. Сделай коммит в Git или скопируй папку `config\` на флешку

### На рабочем ПК

1. Скопируй проект
2. Скопируй папку `config\` из дома
3. Запусти `scripts\start.bat`

Всё! Кэш и настройки синхронизируются автоматически через Docker volumes.

### Использование Git для синхронизации

```bash
# На домашнем ПК
git init
git add .
git commit -m "Initial setup"
git remote add origin YOUR_REPO_URL
git push

# На рабочем ПК
git clone YOUR_REPO_URL
cd smart-media-search
# Добавь свои API ключи в config\config.json
scripts\start.bat
```

**Важно:** Не коммить `config\config.json` с реальными API ключами в публичный репозиторий!

## 🎬 Интеграция в твой проект генерации видео

```python
import requests

def find_media_for_video(script):
    """Найти медиа для скрипта видео"""
    
    # Ищем видео для сцены
    response = requests.post(
        'http://localhost:8000/api/search',
        json={
            'query': f"видео для сцены: {script['scene_description']}",
            'content_types': ['video'],
            'max_results': 5
        }
    )
    
    videos = response.json()['results']
    
    # Ищем музыку
    response = requests.post(
        'http://localhost:8000/api/search',
        json={
            'query': f"музыка {script['mood']} настроение",
            'content_types': ['audio'],
            'max_results': 3
        }
    )
    
    music = response.json()['results']
    
    return {
        'videos': videos,
        'music': music
    }
```

## ⚡ Советы по производительности

1. **Включи кэш** (уже включен по умолчанию)
2. **Начни с малого количества результатов** - `max_results: 10`
3. **Используй специфичные запросы** - "рыбалка на горном озере" лучше чем "природа"
4. **Отключи неиспользуемые провайдеры** - меньше ожидание

## 📊 Проверка статуса системы

```bash
# Health check
curl http://localhost:8000/health

# Статистика кэша
curl http://localhost:8000/api/cache/stats
```

---

**Готово!** Теперь у тебя работает умный поисковик медиа-контента 🎉