from pydantic import BaseModel, Field
from typing import List, Dict, Any
from compiler.intent.extractor import IntentIR
from compiler.core.llm_provider import get_llm_provider
import json

class EntityModel(BaseModel):
    name: str
    description: str
    attributes: List[str]

class ArchitecturePlan(BaseModel):
    frontend: Dict[str, Any] = Field(description="Frontend architecture decisions (pages, state management).")
    backend: Dict[str, Any] = Field(description="Backend architecture decisions (API structure, middleware).")
    database: Dict[str, Any] = Field(description="Database architecture (entities, relationships).")
    authentication: Dict[str, Any] = Field(description="Auth strategy, roles, and boundaries.")
    billing: Dict[str, Any] = Field(description="Monetization strategy and constraints.")
    entities: List[EntityModel] = Field(description="Core database entities required.")

class ArchitectureDesigner:
    def __init__(self):
        self.provider = get_llm_provider()

    def design(self, intent_ir: IntentIR) -> ArchitecturePlan:
        system_instruction = (
            "You are Stage 2: Architecture Design Layer. "
            "Convert the provided Intent IR into a deterministic system architecture. "
            "Determine the entities, relationships, workflows, page structure, API boundaries, and role model. "
            "Ensure the output is highly consistent and structured."
        )
        
        prompt = f"Intent IR:\n{intent_ir.model_dump_json(indent=2)}\n\nDesign the architecture."
        
        plan = self.provider.generate_structured(
            prompt=prompt,
            schema=ArchitecturePlan,
            system_instruction=system_instruction
        )
        return plan
