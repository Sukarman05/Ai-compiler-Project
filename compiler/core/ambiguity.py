from pydantic import BaseModel, Field
from typing import List
from compiler.core.llm_provider import get_llm_provider

class AmbiguityAnalysis(BaseModel):
    is_ambiguous: bool = Field(description="True if the prompt is vague or lacks critical application details (like roles, entities, or basic features).")
    assumptions_made: List[str] = Field(description="List of assumptions the system will make to fill in the missing details. Empty if not ambiguous.")

def analyze_ambiguity(prompt: str) -> AmbiguityAnalysis:
    """
    Stage 9: Ambiguity Resolution System.
    Analyzes the prompt and determines if assumptions need to be made to build a complete app.
    """
    provider = get_llm_provider()
    system_instruction = (
        "You are an Ambiguity Resolution engine for a software compiler. "
        "Analyze the user's natural language application description. "
        "If it is vague (e.g., 'Build a business app'), identify it as ambiguous and "
        "generate a list of reasonable assumptions (e.g., 'Assumed authentication required', 'Assumed admin role') "
        "to allow compilation to proceed. If it is highly detailed, return is_ambiguous=false."
    )
    analysis = provider.generate_structured(
        prompt=prompt,
        schema=AmbiguityAnalysis,
        system_instruction=system_instruction
    )
    return analysis
