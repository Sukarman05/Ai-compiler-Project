from compiler.architecture.designer import ArchitecturePlan
from compiler.schema.schemas import (
    DatabaseSchema, APISchema, UISchema, AuthSchema, BusinessLogicSchema, ExecutableConfig
)
from compiler.core.llm_provider import get_llm_provider
import json

class SchemaGenerator:
    def __init__(self):
        self.provider = get_llm_provider()

    def generate(self, plan: ArchitecturePlan) -> ExecutableConfig:
        plan_json = plan.model_dump_json(indent=2)
        
        # 1. Database Schema
        db_schema = self.provider.generate_structured(
            prompt=f"Architecture Plan:\n{plan_json}\n\nGenerate Database Schema.",
            schema=DatabaseSchema,
            system_instruction="You are Stage 3: DB Schema Generator. Output exact DB tables, fields, types, and references."
        )
        
        # 2. API Schema
        api_schema = self.provider.generate_structured(
            prompt=f"Architecture Plan:\n{plan_json}\nDB Schema:\n{db_schema.model_dump_json()}\n\nGenerate API Schema.",
            schema=APISchema,
            system_instruction="You are Stage 3: API Schema Generator. Output exact endpoints matching the DB Schema."
        )
        
        # 3. UI Schema
        ui_schema = self.provider.generate_structured(
            prompt=f"Architecture Plan:\n{plan_json}\nAPI Schema:\n{api_schema.model_dump_json()}\n\nGenerate UI Schema.",
            schema=UISchema,
            system_instruction="You are Stage 3: UI Schema Generator. Output pages, components, and data sources matching the API."
        )
        
        # 4. Auth Schema
        auth_schema = self.provider.generate_structured(
            prompt=f"Architecture Plan:\n{plan_json}\n\nGenerate Auth Schema.",
            schema=AuthSchema,
            system_instruction="You are Stage 3: Auth Schema Generator. Output roles and specific permissions."
        )
        
        # 5. Business Logic Schema
        business_schema = self.provider.generate_structured(
            prompt=f"Architecture Plan:\n{plan_json}\nAPI Schema:\n{api_schema.model_dump_json()}\nAuth Schema:\n{auth_schema.model_dump_json()}\n\nGenerate Business Logic Schema.",
            schema=BusinessLogicSchema,
            system_instruction="You are Stage 3: Business Logic Generator. Output specific business rules (e.g. premium gating, role checks)."
        )
        
        return ExecutableConfig(
            database_schema=db_schema,
            api_schema=api_schema,
            ui_schema=ui_schema,
            auth_schema=auth_schema,
            business_rules=business_schema
        )
