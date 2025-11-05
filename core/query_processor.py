"""
Query Processor - handles natural language query processing with phi3 mini
"""
import logging
import json
from typing import Dict, Any, List
import ollama

logger = logging.getLogger(__name__)


class QueryProcessor:
    """Processes user queries using LLM to extract structured information"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model = config.get('model', 'phi3:mini')
        self.endpoint = config.get('endpoint', 'http://localhost:11434')
        self.temperature = config.get('temperature', 0.3)
        
        # System prompt for query processing
        self.system_prompt = self._build_system_prompt()
    
    def _build_system_prompt(self) -> str:
        """Build system prompt for the LLM"""
        return """You are a media search query analyzer. Your job is to convert natural language queries into structured search parameters.

Output ONLY valid JSON in this format:
{
  "intent": "find_video" | "find_image" | "find_audio",
  "main_concepts": ["concept1", "concept2"],
  "context": ["context1", "context2"],
  "mood": "calm" | "epic" | "energetic" | "peaceful" | null,
  "style": ["style1", "style2"],
  "suggested_tags": {
    "primary": ["tag1", "tag2"],
    "secondary": ["tag3", "tag4"]
  }
}

Examples:

User: "подбери ролики для видео о рыбалке в горах"
{
  "intent": "find_video",
  "main_concepts": ["fishing", "mountains"],
  "context": ["nature", "outdoor", "water", "river"],
  "mood": "calm",
  "style": ["scenic", "documentary"],
  "suggested_tags": {
    "primary": ["fishing", "mountain", "river", "lake"],
    "secondary": ["nature", "outdoor", "angler", "alpine", "wilderness"]
  }
}

User: "найди эпическую музыку в скандинавском стиле"
{
  "intent": "find_audio",
  "main_concepts": ["music", "scandinavian"],
  "context": ["epic", "nordic", "viking"],
  "mood": "epic",
  "style": ["orchestral", "folk", "cinematic"],
  "suggested_tags": {
    "primary": ["epic", "scandinavian", "nordic", "viking"],
    "secondary": ["orchestral", "cinematic", "folk", "dramatic", "powerful"]
  }
}

User: "красивые закаты на океане"
{
  "intent": "find_image",
  "main_concepts": ["sunset", "ocean"],
  "context": ["nature", "water", "evening"],
  "mood": "peaceful",
  "style": ["scenic", "landscape"],
  "suggested_tags": {
    "primary": ["sunset", "ocean", "sea", "coast"],
    "secondary": ["evening", "sky", "nature", "beach", "horizon"]
  }
}

Remember:
- Use English tags (most stock APIs work better with English)
- Primary tags are most important/specific
- Secondary tags add context and alternatives
- Be concise but comprehensive
- Output ONLY the JSON, no explanations"""

    async def process(self, query: str) -> Dict[str, Any]:
        """
        Process user query into structured format
        
        Args:
            query: Natural language query from user
            
        Returns:
            Structured query parameters
        """
        logger.info(f"Processing query: {query}")
        
        try:
            # Call Ollama API
            response = ollama.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': self.system_prompt},
                    {'role': 'user', 'content': query}
                ],
                options={
                    'temperature': self.temperature,
                    'num_predict': 500
                }
            )
            
            # Extract and parse JSON from response
            content = response['message']['content'].strip()
            
            # Try to extract JSON if wrapped in markdown
            if '```json' in content:
                content = content.split('```json')[1].split('```')[0].strip()
            elif '```' in content:
                content = content.split('```')[1].split('```')[0].strip()
            
            parsed = json.loads(content)
            
            # Validate structure
            parsed = self._validate_and_enrich(parsed, query)
            
            logger.info(f"Processed successfully: {parsed['intent']}")
            return parsed
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            return self._fallback_processing(query)
            
        except Exception as e:
            logger.error(f"Query processing error: {e}", exc_info=True)
            return self._fallback_processing(query)
    
    def _validate_and_enrich(self, parsed: Dict[str, Any], original_query: str) -> Dict[str, Any]:
        """Validate and enrich parsed data"""
        # Ensure required fields
        required = ['intent', 'main_concepts', 'suggested_tags']
        for field in required:
            if field not in parsed:
                logger.warning(f"Missing field: {field}")
                return self._fallback_processing(original_query)
        
        # Add original query
        parsed['original_query'] = original_query
        
        # Determine content types from intent
        intent_map = {
            'find_video': ['video'],
            'find_image': ['image', 'photo'],
            'find_audio': ['audio', 'music']
        }
        parsed['content_types'] = intent_map.get(parsed['intent'], ['video', 'image'])
        
        # Ensure tags structure
        if 'primary' not in parsed['suggested_tags']:
            parsed['suggested_tags']['primary'] = parsed['main_concepts']
        if 'secondary' not in parsed['suggested_tags']:
            parsed['suggested_tags']['secondary'] = parsed.get('context', [])
        
        return parsed
    
    def _fallback_processing(self, query: str) -> Dict[str, Any]:
        """Simple keyword-based fallback when LLM fails"""
        logger.warning("Using fallback processing")
        
        # Simple keyword extraction
        keywords = [word.lower() for word in query.split() if len(word) > 3]
        
        # Detect intent from keywords
        video_keywords = ['видео', 'ролик', 'video', 'footage', 'clip']
        audio_keywords = ['музыка', 'звук', 'audio', 'music', 'sound']
        
        query_lower = query.lower()
        if any(k in query_lower for k in video_keywords):
            intent = 'find_video'
        elif any(k in query_lower for k in audio_keywords):
            intent = 'find_audio'
        else:
            intent = 'find_image'
        
        return {
            'intent': intent,
            'main_concepts': keywords[:3],
            'context': keywords[3:6] if len(keywords) > 3 else [],
            'mood': None,
            'style': [],
            'suggested_tags': {
                'primary': keywords[:5],
                'secondary': keywords[5:10] if len(keywords) > 5 else []
            },
            'original_query': query,
            'content_types': ['video', 'image'] if intent == 'find_video' else ['audio'],
            'fallback': True
        }
    
    async def get_suggestions(self, partial_query: str) -> List[str]:
        """Get query completion suggestions"""
        # Simple implementation - can be enhanced with history/popular queries
        suggestions = [
            f"{partial_query} видео",
            f"{partial_query} фото",
            f"{partial_query} музыка"
        ]
        return suggestions[:3]