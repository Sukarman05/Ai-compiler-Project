import os
import json
from typing import Type, TypeVar, Any
from pydantic import BaseModel
from google import genai
from google.genai import types
from tenacity import retry, wait_exponential, stop_after_attempt

T = TypeVar('T', bound=BaseModel)

class LLMProvider:
    def generate_structured(self, prompt: str, schema: Type[T], system_instruction: str = None) -> T:
        raise NotImplementedError

class GeminiProvider(LLMProvider):
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is not set")
        self.client = genai.Client(api_key=self.api_key)
        self.model = "gemini-3.5-flash" # Upgraded to 3.5 flash since 1.5 is deprecated

    @retry(wait=wait_exponential(multiplier=1, min=2, max=10), stop=stop_after_attempt(5))
    def generate_structured(self, prompt: str, schema: Type[T], system_instruction: str = None) -> T:
        schema_json = schema.model_json_schema()
        
        system_prompt = system_instruction or "You are a helpful AI assistant."
        system_prompt += f"\n\nYou MUST return your response as a raw, valid JSON object that strictly conforms to the following JSON schema:\n{json.dumps(schema_json)}\n\nDo NOT wrap the JSON in Markdown formatting (e.g. ```json). Output ONLY the JSON object."

        config_kwargs = {
            "response_mime_type": "application/json",
            "temperature": 0.0, # Stage 7 requirement: Deterministic Generation
        }
        if system_prompt:
            config_kwargs["system_instruction"] = system_prompt
            
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(**config_kwargs),
        )
        # Parse the JSON response into the Pydantic model
        response_text = response.text
        # Sometimes the model might wrap in ```json ... ``` even with mime_type set.
        if response_text.startswith("```json"):
            response_text = response_text[7:-3].strip()
        elif response_text.startswith("```"):
            response_text = response_text[3:-3].strip()
            
        data = json.loads(response_text)
        return schema(**data)

class OpenAIProvider(LLMProvider):
    def __init__(self):
        import openai
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is not set")
        self.client = openai.OpenAI(api_key=self.api_key)
        self.model = "gpt-4o"

    def generate_structured(self, prompt: str, schema: Type[T], system_instruction: str = None) -> T:
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})
        
        response = self.client.beta.chat.completions.parse(
            model=self.model,
            messages=messages,
            response_format=schema,
            temperature=0.0
        )
        return response.choices[0].message.parsed

class AnthropicProvider(LLMProvider):
    def __init__(self):
        import anthropic
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY is not set")
        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = "claude-3-5-sonnet-20241022"

    def generate_structured(self, prompt: str, schema: Type[T], system_instruction: str = None) -> T:
        schema_json = schema.model_json_schema()
        
        system_prompt = system_instruction or "You are a helpful AI assistant."
        system_prompt += f"\n\nYou MUST return your response as a raw, valid JSON object that strictly conforms to the following JSON schema:\n{json.dumps(schema_json)}\n\nDo NOT wrap the JSON in Markdown formatting (e.g. ```json). Output ONLY the JSON object starting with {{."
        
        message = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            temperature=0.0,
            system=system_prompt,
            messages=[
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": "{"}
            ]
        )
        
        # Anthropic prefill means the response starts after the "{", so we prepend it back
        response_text = "{" + message.content[0].text
        data = json.loads(response_text)
        return schema(**data)

class MockProvider(LLMProvider):
    def generate_structured(self, prompt: str, schema: Type[T], system_instruction: str = None) -> T:
        import time
        time.sleep(1.5) # Simulate AI processing time
        
        name = schema.__name__
        if name == "AmbiguityAnalysis":
            data = {
                "is_ambiguous": False,
                "assumptions_made": ["Assumed standard REST API conventions for CRUD endpoints"]
            }
        elif name == "IntentIR":
            data = {
                "core_purpose": "A mock CRM application generated for demonstration.",
                "features": ["User Authentication", "Dashboard", "Contact Management", "Analytics"],
                "target_audience": "Sales teams",
                "ambiguity_flags": [],
                "clarifying_questions": [],
                "complexity_score": 5
            }
        elif name == "ArchitecturePlan":
            data = {
                "frontend": {
                    "framework": "Next.js",
                    "components": ["Login", "Dashboard", "ContactList", "AnalyticsChart"],
                    "state_management": "React Context"
                },
                "backend": {
                    "framework": "FastAPI",
                    "endpoints": ["/auth/login", "/api/contacts", "/api/analytics"],
                    "database_orm": "SQLAlchemy"
                },
                "database": {
                    "type": "PostgreSQL",
                    "tables": ["users", "contacts", "analytics_data"]
                },
                "infrastructure": {
                    "hosting": "Docker",
                    "caching": "Redis"
                }
            }
        elif name == "DatabaseSchema":
            data = {
                "tables": [
                    {
                        "name": "users",
                        "fields": [
                            {"name": "id", "type": "integer", "is_primary": True, "is_required": True},
                            {"name": "email", "type": "string", "is_primary": False, "is_required": True}
                        ],
                        "indexes": []
                    },
                    {
                        "name": "contacts",
                        "fields": [
                            {"name": "id", "type": "integer", "is_primary": True, "is_required": True},
                            {"name": "user_id", "type": "integer", "is_primary": False, "is_required": True, "references": "users.id"},
                            {"name": "name", "type": "string", "is_primary": False, "is_required": True}
                        ],
                        "indexes": []
                    }
                ]
            }
        elif name == "APISchema":
            data = {
                "endpoints": [
                    {
                        "route": "/api/contacts",
                        "method": "GET",
                        "request_schema": {},
                        "response_schema": {},
                        "validation_rules": [],
                        "auth_requirements": ["user"]
                    }
                ]
            }
        elif name == "UISchema":
            data = {
                "pages": [
                    {
                        "path": "/dashboard",
                        "name": "Dashboard",
                        "layout": "sidebar",
                        "components": [
                            {
                                "type": "table",
                                "name": "ContactList",
                                "props": {},
                                "data_source": "/api/contacts"
                            }
                        ]
                    }
                ],
                "navigation": [{"label": "Dashboard", "link": "/dashboard"}]
            }
        elif name == "AuthSchema":
            data = {
                "roles": [
                    {"name": "user", "permissions": ["read:contacts"]}
                ]
            }
        elif name == "BusinessLogicSchema":
            data = {
                "rules": [
                    {
                        "name": "Require Login",
                        "description": "Must be logged in to view contacts",
                        "condition": "auth != null",
                        "action": "allow",
                        "target_api_route": "/api/contacts"
                    }
                ]
            }
        else:
            # Fallback empty object, pydantic might complain if required fields are missing
            data = {}
            
        return schema(**data)

def get_llm_provider() -> LLMProvider:
    provider_name = os.getenv("DEFAULT_LLM_PROVIDER", "gemini").lower()
    if provider_name == "openai":
        return OpenAIProvider()
    elif provider_name == "anthropic":
        return AnthropicProvider()
    elif provider_name == "mock":
        return MockProvider()
    else:
        return GeminiProvider()
