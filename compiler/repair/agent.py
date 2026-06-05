from compiler.schema.schemas import ExecutableConfig, DatabaseSchema, APISchema, UISchema, AuthSchema, BusinessLogicSchema
from compiler.validation.engine import ValidationEngine, ValidationResult
from compiler.core.llm_provider import get_llm_provider
import copy

class RepairEngine:
    def __init__(self):
        self.provider = get_llm_provider()
        self.validator = ValidationEngine()
        self.max_retries = 3
        self.attempts_taken = 0

    def repair(self, config: ExecutableConfig) -> ExecutableConfig:
        current_config = copy.deepcopy(config)
        self.attempts_taken = 0
        
        for attempt in range(self.max_retries):
            self.attempts_taken = attempt + 1
            validation_result = self.validator.validate(current_config)
            
            if validation_result.is_valid:
                return current_config
                
            print(f"Repair attempt {attempt + 1}/{self.max_retries}. Errors: {len(validation_result.errors)}")
            
            # Localize errors to specific layers
            db_errors = [e for e in validation_result.errors if e.layer == "DB-Integrity"]
            ui_api_errors = [e for e in validation_result.errors if e.layer == "UI-API"]
            auth_api_errors = [e for e in validation_result.errors if e.layer == "Auth-API"]
            
            # Target generation
            if db_errors:
                current_config.database_schema = self._repair_db(current_config.database_schema, db_errors)
            
            if ui_api_errors:
                # If UI uses unknown API, we can either fix UI or fix API. Usually we fix UI.
                current_config.ui_schema = self._repair_ui(current_config.ui_schema, current_config.api_schema, ui_api_errors)
                
            if auth_api_errors:
                # If API uses unknown Auth role, fix API to use valid roles
                current_config.api_schema = self._repair_api_auth(current_config.api_schema, current_config.auth_schema, auth_api_errors)
                
        # Return whatever we have after max retries (might still be invalid)
        return current_config

    def _repair_db(self, schema: DatabaseSchema, errors: list) -> DatabaseSchema:
        prompt = f"Current DB Schema:\n{schema.model_dump_json()}\n\nErrors:\n"
        prompt += "\n".join([f"- {e.message}" for e in errors])
        prompt += "\n\nFix the Database Schema. Ensure all references exist."
        
        return self.provider.generate_structured(
            prompt=prompt,
            schema=DatabaseSchema,
            system_instruction="You are a Repair Engine for DB Schema. Fix the provided errors."
        )

    def _repair_ui(self, ui_schema: UISchema, api_schema: APISchema, errors: list) -> UISchema:
        prompt = f"Current UI Schema:\n{ui_schema.model_dump_json()}\n\nValid API Schema:\n{api_schema.model_dump_json()}\n\nErrors:\n"
        prompt += "\n".join([f"- {e.message}" for e in errors])
        prompt += "\n\nFix the UI Schema data_source routes to match valid API endpoints."
        
        return self.provider.generate_structured(
            prompt=prompt,
            schema=UISchema,
            system_instruction="You are a Repair Engine for UI Schema. Fix the provided errors."
        )

    def _repair_api_auth(self, api_schema: APISchema, auth_schema: AuthSchema, errors: list) -> APISchema:
        prompt = f"Current API Schema:\n{api_schema.model_dump_json()}\n\nValid Auth Schema:\n{auth_schema.model_dump_json()}\n\nErrors:\n"
        prompt += "\n".join([f"- {e.message}" for e in errors])
        prompt += "\n\nFix the API Schema auth_requirements to use valid roles."
        
        return self.provider.generate_structured(
            prompt=prompt,
            schema=APISchema,
            system_instruction="You are a Repair Engine for API Schema. Fix the provided errors."
        )
