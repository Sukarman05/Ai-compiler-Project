import pytest
from compiler.intent.extractor import IntentExtractor, IntentIR
from compiler.core.ambiguity import AmbiguityAnalysis

# Mock the LLM Provider to avoid API calls during tests
class MockProvider:
    def generate_structured(self, prompt, schema, system_instruction=None):
        if schema == AmbiguityAnalysis:
            return AmbiguityAnalysis(is_ambiguous=False, assumptions_made=[])
        if schema == IntentIR:
            return IntentIR(
                app_type="CRM",
                roles=["Admin"],
                features=["Contacts"],
                constraints={},
                assumptions=[]
            )
        raise NotImplementedError

def test_intent_extraction(monkeypatch):
    from compiler.intent import extractor
    monkeypatch.setattr(extractor, "get_llm_provider", lambda: MockProvider())
    
    intent_extractor = IntentExtractor()
    ir = intent_extractor.extract("Build a CRM")
    
    assert ir.app_type == "CRM"
    assert "Admin" in ir.roles
