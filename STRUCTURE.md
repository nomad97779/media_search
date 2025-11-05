# Структура проекта Smart Media Search

## 📂 Полная структура директорий

```
smart-media-search/
│
├── 📁 config/                      # Конфигурационные файлы
│   ├── config.json                 # Основная конфигурация (НЕ коммитить с ключами!)
│   └── config.example.json         # Пример конфигурации
│
├── 📁 core/                        # Основная логика системы
│   ├── __init__.py
│   ├── query_processor.py          # Обработка запросов через phi3
│   ├── provider_registry.py        # Реестр провайдеров
│   ├── result_aggregator.py        # Агрегация результатов
│   ├── cache_manager.py            # Управление кэшем
│   └── base_provider.py            # Базовый класс провайдера
│
├── 📁 providers/                   # Реализации провайдеров
│   ├── __init__.py
│   ├── pexels_provider.py          # Pexels API
│   ├── pixabay_provider.py         # Pixabay API
│   ├── unsplash_provider.py        # Unsplash API (stub)
│   └── freesound_provider.py       # Freesound API (stub)
│
├── 📁 data/                        # Данные приложения
│   ├── cache/                      # Кэш поисковых запросов
│   │   ├── 00/
│   │   ├── 01/
│   │   └── ...
│   └── .gitkeep
│
├── 📁 logs/                        # Логи приложения
│   ├── app.log
│   └── .gitkeep
│
├── 📁 scripts/                     # Скрипты управления
│   ├── setup.bat                   # Установка и настройка
│   ├── start.bat                   # Запуск системы
│   ├── stop.bat                    # Остановка системы
│   ├── logs.bat                    # Просмотр логов
│   ├── status.bat                  # Статус системы
│   └── clean.bat                   # Очистка кэша и логов
│
├── 📁 web_ui/                      # Web интерфейс (опционально)
│   ├── Dockerfile
│   ├── index.html
│   └── ...
│
├── 📄 main.py                      # Главный файл приложения
├── 📄 api_server.py                # FastAPI сервер
├── 📄 Dockerfile                   # Docker образ приложения
├── 📄 docker-compose.yml           # Docker Compose конфигурация
├── 📄 requirements.txt             # Python зависимости
├── 📄 .env.example                 # Пример переменных окружения
├── 📄 .gitignore                   # Git ignore правила
│
├── 📄 README.md                    # Основная документация
├── 📄 QUICKSTART.md                # Быстрый старт
└── 📄 STRUCTURE.md                 # Этот файл

```

## 🔍 Описание компонентов

### Core Components (папка `core/`)

#### 1. **query_processor.py**
**Цель:** Преобразование естественного языка в структурированные поисковые запросы

**Основной класс:** `QueryProcessor`

**Что делает:**
- Отправляет пользовательский запрос в phi3 mini
- Получает структурированный JSON с тегами и метаданными
- Fallback на простой keyword search если LLM не справилась

**Пример работы:**
```
Вход: "найди эпическую музыку в скандинавском стиле"
↓
LLM обработка
↓
Выход: {
  "intent": "find_audio",
  "main_concepts": ["music", "scandinavian"],
  "suggested_tags": {
    "primary": ["epic", "nordic", "viking"],
    "secondary": ["orchestral", "folk", "cinematic"]
  }
}
```

#### 2. **provider_registry.py**
**Цель:** Управление всеми провайдерами медиа

**Основной класс:** `ProviderRegistry`

**Что делает:**
- Автоматически находит все провайдеры (built-in + custom)
- Регистрирует и инициализирует их
- Выбирает подходящие провайдеры для конкретного запроса
- Проверяет здоровье провайдеров

**Пример:**
```python
# Получить провайдеры для видео
providers = registry.get_providers_for_query({
    'content_types': ['video']
})
# Вернёт: [PexelsProvider, PixabayProvider]
```

#### 3. **result_aggregator.py**
**Цель:** Сбор и ранжирование результатов

**Основной класс:** `ResultAggregator`

**Что делает:**
- Параллельно запрашивает несколько провайдеров
- Обрабатывает ошибки (если один упал, другие работают)
- Удаляет дубликаты
- Ранжирует по релевантности
- Объединяет результаты

**Пример:**
```
Query → [Pexels, Pixabay, Unsplash] параллельно
         ↓        ↓          ↓
      20 results | 15 results | 18 results
         ↓
   Deduplicate & Rank
         ↓
   Top 20 results
```

#### 4. **cache_manager.py**
**Цель:** Кэширование для экономии API запросов

**Основной класс:** `CacheManager`

**Что делает:**
- Кэширует результаты поисков в файловую систему
- TTL (Time To Live) - автоматически удаляет старые записи
- Статистика (hit rate, размер кэша)

**Структура кэша:**
```
data/cache/
├── ab/
│   ├── abc123...json
│   └── abd456...json
├── cd/
│   └── cde789...json
```

#### 5. **base_provider.py**
**Цель:** Базовый класс для всех провайдеров

**Основной класс:** `BaseProvider` (абстрактный)

**Что предоставляет:**
- Rate limiting
- Валидация запросов
- Расчёт релевантности
- Унифицированный интерфейс

**Контракт провайдера:**
```python
class CustomProvider(BaseProvider):
    async def search(self, query, max_results):
        # Твоя реализация
        pass
    
    def get_metadata(self):
        # Информация о провайдере
        pass
```

### Providers (папка `providers/`)

#### Структура провайдера

Каждый провайдер:
1. Наследуется от `BaseProvider`
2. Реализует `search()` - основной поиск
3. Реализует `get_metadata()` - информация о себе
4. Обрабатывает API своего стока
5. Преобразует результаты в `MediaResult`

#### Пример: pexels_provider.py

```python
class PexelsProvider(BaseProvider):
    async def search(self, query, max_results):
        # 1. Извлечь теги из query
        # 2. Сформировать запрос к Pexels API
        # 3. Отправить запрос
        # 4. Распарсить ответ
        # 5. Вернуть List[MediaResult]
```

### Main Application Files

#### main.py
**Главный оркестратор системы**

```python
SmartMediaSearch
├── initialize()      # Инициализация всех компонентов
├── search()          # Основной метод поиска
├── get_suggestions() # Подсказки для запроса
└── health_check()    # Проверка здоровья
```

**Поток данных:**
```
User Query
    ↓
QueryProcessor (phi3)
    ↓
ProviderRegistry (выбор провайдеров)
    ↓
ResultAggregator (параллельный поиск)
    ↓
CacheManager (кэширование)
    ↓
Response
```

#### api_server.py
**FastAPI REST API сервер**

**Эндпоинты:**
- `POST /api/search` - Основной поиск
- `GET /api/search?q=...` - Простой GET запрос
- `GET /api/suggestions` - Автодополнение
- `GET /health` - Здоровье системы
- `GET /api/cache/stats` - Статистика кэша
- `POST /api/cache/clear` - Очистка кэша

### Docker Configuration

#### docker-compose.yml
**Определяет 4 сервиса:**

1. **ollama** - LLM inference сервер (phi3)
2. **redis** - Кэш (не используется в текущей версии, файловый кэш)
3. **smart_media_search** - Основное приложение
4. **web_ui** - Web интерфейс (опционально)

**Volumes (постоянное хранилище):**
- `ollama_data` - Модели LLM
- `redis_data` - Redis данные
- `./data` - Кэш приложения
- `./config` - Конфигурация
- `./logs` - Логи

#### Dockerfile
**Создаёт образ приложения:**
1. Python 3.11 slim
2. Устанавливает зависимости
3. Копирует код
4. Настраивает окружение
5. Запускает api_server.py

## 🔄 Жизненный цикл запроса

### 1. Пользователь делает запрос

```http
POST /api/search
{
  "query": "рыбалка в горах",
  "max_results": 20
}
```

### 2. API Server (api_server.py)

```python
@app.post("/api/search")
async def search(request):
    result = await sms.search(
        query=request.query,
        max_results=request.max_results
    )
    return result
```

### 3. Main Application (main.py)

```python
async def search(self, query, max_results):
    # 3.1. Обработка через LLM
    processed = await query_processor.process(query)
    
    # 3.2. Проверка кэша
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    # 3.3. Поиск через провайдеры
    results = await aggregator.search(processed, max_results)
    
    # 3.4. Кэширование
    await cache.set(cache_key, results)
    
    return results
```

### 4. Query Processor (query_processor.py)

```python
async def process(self, query):
    # Отправка в Ollama (phi3)
    response = ollama.chat(
        model='phi3:mini',
        messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': query}
        ]
    )
    
    # Парсинг JSON ответа
    parsed = json.loads(response['message']['content'])
    return parsed
```

### 5. Result Aggregator (result_aggregator.py)

```python
async def search(self, query, max_results):
    # Получить подходящие провайдеры
    providers = registry.get_providers_for_query(query)
    
    # Параллельный поиск
    tasks = [
        provider.search(query, max_results)
        for provider in providers
    ]
    results = await asyncio.gather(*tasks)
    
    # Объединение и ранжирование
    return self._rank_results(flatten(results))
```

### 6. Provider (например, pexels_provider.py)

```python
async def search(self, query, max_results):
    # Извлечь теги
    tags = self._extract_tags(query)
    
    # Запрос к API
    async with aiohttp.ClientSession() as session:
        response = await session.get(
            'https://api.pexels.com/v1/search',
            params={'query': ' '.join(tags)},
            headers={'Authorization': self.api_key}
        )
        data = await response.json()
    
    # Преобразование в MediaResult
    return [
        MediaResult(
            provider='pexels',
            type='video',
            url=item['url'],
            ...
        )
        for item in data['videos']
    ]
```

### 7. Возврат результата клиенту

```json
{
  "query": "рыбалка в горах",
  "results": [
    {
      "provider": "pexels",
      "type": "video",
      "url": "https://...",
      "title": "Mountain Fishing",
      ...
    }
  ],
  "metadata": {
    "total_found": 15,
    "search_time": 1.2,
    "providers_used": ["pexels", "pixabay"]
  }
}
```

## 🔌 Расширение системы

### Добавление нового провайдера

1. **Создай файл** `providers/new_provider.py`
2. **Наследуй** `BaseProvider`
3. **Реализуй** `search()` и `get_metadata()`
4. **Добавь конфиг** в `config/config.json`
5. **Перезапусти** систему

### Изменение логики обработки запросов

Отредактируй `core/query_processor.py`:
- Измени `system_prompt` для другого поведения LLM
- Добавь fallback логику
- Настрой температуру и параметры

### Изменение ранжирования результатов

Отредактируй `core/result_aggregator.py`:
- Метод `_rank_results()` - основная логика
- Добавь новые факторы (популярность, дата, размер)
- Реализуй ML-модель для ранжирования

## 📊 Мониторинг и отладка

### Логи

```bash
# Все логи
docker-compose logs -f

# Только приложение
docker-compose logs -f smart_media_search

# Только Ollama
docker-compose logs -f ollama
```

### Проверка здоровья

```bash
curl http://localhost:8000/health
```

### Статистика кэша

```bash
curl http://localhost:8000/api/cache/stats
```

---

**Теперь ты знаешь как устроена вся система! 🎉**