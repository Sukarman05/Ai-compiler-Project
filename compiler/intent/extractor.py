from pydantic import BaseModel, Field
from typing import List, Dict, Any
from compiler.core.llm_provider import get_llm_provider
from compiler.core.ambiguity import analyze_ambiguity

class IntentIR(BaseModel):
    app_type: str = Field(description="The primary category of the application (e.g., 'CRM', 'HRMS', 'Marketplace').")
    roles: List[str] = Field(description="The distinct user roles in the application.")
    features: List[str] = Field(description="High-level features to be built.")
    constraints: Dict[str, Any] = Field(description="Specific rules, monetization, or permissions mentioned in the prompt.")
    assumptions: List[str] = Field(default=[], description="Assumptions made by the Ambiguity Engine.")

class IntentExtractor:
    def __init__(self):
        self.provider = get_llm_provider()
        
    def extract(self, prompt: str) -> IntentIR:
        # Step 1: Ambiguity Resolution
        ambiguity = analyze_ambiguity(prompt)
        
        # Step 2: Intent Extraction
        system_instruction = (
            "You are Stage 1: Intent Extraction Engine. "
            "Extract the core intent, entities, workflows, permissions, monetization, and roles from the user's prompt. "
            "Output MUST be in the IntentIR structure."
        )
        
        # If ambiguous, we append the assumptions so the extractor can incorporate them
        extraction_prompt = prompt
        if ambiguity.is_ambiguous and ambiguity.assumptions_made:
            assumptions_text = "\n".join([f"- {a}" for a in ambiguity.assumptions_made])
            extraction_prompt += f"\n\nAmbiguity Engine assumptions to incorporate:\n{assumptions_text}"
            
        intent_ir = self.provider.generate_structured(
            prompt=extraction_prompt,
            schema=IntentIR,
            system_instruction=system_instruction
        )
        
        # Store assumptions in the IR
        if ambiguity.is_ambiguous:
            intent_ir.assumptions = ambiguity.assumptions_made
            
        return intent_ir
