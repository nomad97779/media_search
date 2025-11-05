# Smart Media Search 🎬🎵🖼️

AI-powered media search system that uses **phi3 mini** to intelligently search across multiple stock media platforms (Pexels, Pixabay, Unsplash, Freesound) with natural language queries.

## 🌟 Features

- **Natural Language Search**: Just describe what you need - "найди эпическую музыку в скандинавском стиле"
- **Multiple Providers**: Searches across Pexels, Pixabay, Unsplash, and Freesound simultaneously
- **AI-Powered**: Uses phi3 mini LLM to understand context and intent
- **Smart Caching**: Reduces API calls and speeds up repeated searches
- **Extensible**: Easy to add new providers
- **Cross-Platform**: Works on any machine with Docker (optimized for Windows)
- **REST API**: Easy integration into other projects

## 📋 Prerequisites

- **Docker Desktop** (https://www.docker.com/products/docker-desktop)
- **8GB+ RAM** recommended
- **API Keys** for providers you want to use:
  - Pexels: https://www.pexels.com/api/
  - Pixabay: https://pixabay.com/api/docs/
  - Unsplash: https://unsplash.com/developers
  - Freesound: https://freesound.org/apiv2/apply/

## 🚀 Quick Start

### 1. Clone/Download the Project

```bash
git clone <repository-url>
cd smart-media-search
```

### 2. Run Setup

**Windows:**
```batch
scripts\setup.bat
```

This will:
- Create necessary directories
- Generate default configuration
- Pull phi3 mini model
- Set up Docker containers

### 3. Configure API Keys

Edit `config/config.json` and add your API keys:

```json
{
  "providers": {
    "pexels": {
      "enabled": true,
      "api_key": "YOUR_PEXELS_API_KEY_HERE",
      ...
    },
    ...
  }
}
```

**Note:** You can leave providers disabled if you don't have their API keys yet.

### 4. Start the System

**Windows:**
```batch
scripts\start.bat
```

The system will be available at:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### 5. Test the Search

**Using curl:**
```bash
curl -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "подбери ролики о рыбалке в горах", "max_results": 10}'
```

**Using browser:**
Visit http://localhost:8000/docs and try the interactive API

**Using Python:**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/search",
    json={
        "query": "эпическая музыка",
        "content_types": ["audio"],
        "max_results": 20
    }
)

results = response.json()
for item in results['results']:
    print(f"{item['title']} - {item['url']}")
```

## 📁 Project Structure

```
smart-media-search/
├── config/
│   └── config.json          # Configuration file (API keys, settings)
├── core/
│   ├── query_processor.py   # LLM query processing
│   ├── provider_registry.py # Provider management
│   ├── result_aggregator.py # Result aggregation
│   ├── cache_manager.py     # Caching logic
│   └── base_provider.py     # Base provider class
├── providers/
│   ├── pexels_provider.py   # Pexels implementation
│   ├── pixabay_provider.py  # Pixabay implementation
│   ├── unsplash_provider.py # Unsplash implementation
│   └── freesound_provider.py # Freesound implementation
├── data/
│   └── cache/               # Cache storage
├── logs/                    # Application logs
├── scripts/
│   ├── setup.bat           # Setup script
│   ├── start.bat           # Start script
│   ├── stop.bat            # Stop script
│   └── logs.bat            # View logs
├── main.py                 # Main application logic
├── api_server.py           # FastAPI server
├── docker-compose.yml      # Docker composition
├── Dockerfile              # Application container
└── requirements.txt        # Python dependencies
```

## 🎯 Usage Examples

### Basic Search
```python
# Video search
{"query": "рыбалка в горах"}

# Image search
{"query": "красивые закаты на океане"}

# Audio search
{"query": "эпическая музыка в скандинавском стиле"}
```

### Advanced Search
```python
# Filter by content type
{
  "query": "природа", 
  "content_types": ["video", "image"],
  "max_results": 50
}

# Audio only
{
  "query": "релаксирующая музыка",
  "content_types": ["audio"],
  "max_results": 10
}
```

## 🔧 Configuration

### LLM Settings (`config.json`)

```json
{
  "llm": {
    "model": "phi3:mini",        // Model to use
    "temperature": 0.3,          // Creativity (0-1)
    "endpoint": "http://ollama:11434"
  }
}
```

### Cache Settings

```json
{
  "cache": {
    "enabled": true,
    "ttl": 3600,                 // Time to live (seconds)
    "path": "data/cache"
  }
}
```

### Provider Settings

```json
{
  "providers": {
    "pexels": {
      "enabled": true,           // Enable/disable provider
      "api_key": "...",
      "priority": 1,             // Lower = higher priority
      "rate_limit": 200          // Requests per hour
    }
  }
}
```

## 🔌 Adding Custom Providers

1. Create a new file in `providers/` (e.g., `custom_provider.py`)
2. Extend `BaseProvider`:

```python
from core.base_provider import BaseProvider, MediaResult

class CustomProvider(BaseProvider):
    async def search(self, query, max_results=20):
        # Your search implementation
        return [MediaResult(...)]
    
    def get_metadata(self):
        return {
            'name': 'custom',
            'supported_types': ['video', 'image']
        }
```

3. Add configuration to `config.json`:

```json
{
  "providers": {
    "custom": {
      "enabled": true,
      "api_key": "...",
      "priority": 5
    }
  }
}
```

4. Restart the system

## 📊 Monitoring

### Check System Health
```bash
curl http://localhost:8000/health
```

### View Cache Statistics
```bash
curl http://localhost:8000/api/cache/stats
```

### View Logs
```batch
scripts\logs.bat
```

Or with Docker:
```bash
docker-compose logs -f
```

## 🐛 Troubleshooting

### Container won't start
```batch
# Check Docker status
docker info

# View logs
docker-compose logs

# Rebuild containers
docker-compose up -d --build
```

### phi3 model not loading
```batch
# Manually pull the model
docker exec sms_ollama ollama pull phi3:mini
```

### API returns empty results
1. Check if API keys are correctly set in `config/config.json`
2. Verify providers are enabled
3. Check rate limits: `curl http://localhost:8000/health`

### Cache issues
```batch
# Clear cache
curl -X POST http://localhost:8000/api/cache/clear

# Or manually
rm -rf data/cache/*
```

## 🔄 Syncing Between Machines

All important data is in these directories:
- `config/` - Your API keys and settings
- `data/` - Cache (can be ignored)
- `providers/` - Custom providers you added

**To sync:**
1. Commit `config/` and `providers/` to git (or sync via cloud)
2. On new machine, run `scripts\setup.bat`
3. Copy your `config/config.json`
4. Run `scripts\start.bat`

**Using Git:**
```bash
# On machine A
git add config/ providers/
git commit -m "Update config"
git push

# On machine B
git pull
scripts\start.bat
```

## 📝 API Documentation

Once running, visit: **http://localhost:8000/docs**

### Main Endpoints

- `POST /api/search` - Search for media
- `GET /api/search?q=query` - Simple search
- `GET /api/suggestions?q=partial` - Get suggestions
- `GET /health` - System health
- `GET /api/cache/stats` - Cache statistics
- `POST /api/cache/clear` - Clear cache

## 🎨 Web UI (Optional)

A simple web interface is included but disabled by default.

To enable:
1. Uncomment `web_ui` service in `docker-compose.yml`
2. Restart: `scripts\stop.bat` then `scripts\start.bat`
3. Visit: http://localhost:3000

## 🚀 Performance Tips

1. **Enable caching** - Dramatically speeds up repeated queries
2. **Adjust max_results** - Start with fewer results for faster responses
3. **Disable unused providers** - Set `"enabled": false` for providers you don't use
4. **Use specific queries** - More specific = better results = faster

## 📜 License

MIT License - Feel free to use in your projects!

## 🤝 Contributing

Contributions welcome! To add new providers:
1. Fork the repo
2. Add provider in `providers/`
3. Update documentation
4. Submit PR

## 💡 Use Cases

- **Video Production**: Find stock footage for your projects
- **Content Creation**: Search for background music
- **Presentations**: Find relevant images quickly
- **Automation**: Integrate into video generation pipelines
- **Research**: Gather media assets programmatically

## 📞 Support

- **Issues**: Open an issue on GitHub
- **Discussions**: Use GitHub Discussions
- **API Docs**: http://localhost:8000/docs

---

**Happy Searching! 🎉**