import asyncio
import os
import json
from compiler.intent.extractor import IntentExtractor
from compiler.architecture.designer import ArchitectureDesigner
from compiler.schema.generator import SchemaGenerator
from compiler.validation.engine import ValidationEngine
from compiler.repair.agent import RepairEngine
from compiler.runtime.generator import RuntimeGenerator

# Ensure env vars are loaded
from dotenv import load_dotenv
load_dotenv()

def main():
    print("========================================")
    print(" AI Application Compiler - CLI Mode ")
    print("========================================")
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key":
        print("\nERROR: Please set your GEMINI_API_KEY in the .env file before running!")
        return

    prompt = input("\nEnter your application specification prompt:\n> ")
    if not prompt.strip():
        print("Prompt cannot be empty.")
        return

    print("\n[1/6] Extracting Intent...")
    extractor = IntentExtractor()
    intent_ir = extractor.extract(prompt)
    
    print("[2/6] Designing Architecture...")
    designer = ArchitectureDesigner()
    arch_plan = designer.design(intent_ir)
    
    print("[3/6] Generating Schemas...")
    schema_gen = SchemaGenerator()
    config = schema_gen.generate(arch_plan)
    
    print("[4/6] Validating Consistency...")
    validator = ValidationEngine()
    val_result = validator.validate(config)
    
    if not val_result.is_valid:
        print("[5/6] Validation failed. Attempting Repairs...")
        repair_engine = RepairEngine()
        config = repair_engine.repair(config)
        val_result = validator.validate(config)
        if val_result.is_valid:
            print(" -> Repair successful!")
        else:
            print(" -> Repair failed. Generating anyway.")
    else:
        print("[5/6] Validation passed. No repairs needed.")
        
    print("[6/6] Generating Executable Application Runtime...")
    runtime_gen = RuntimeGenerator(output_dir="outputs/cli_generated_app")
    runtime_gen.generate(config)
    
    # Save the JSON config
    os.makedirs("outputs", exist_ok=True)
    with open("outputs/compiled_config.json", "w") as f:
        f.write(config.model_dump_json(indent=2))
        
    print("\n========================================")
    print(" SUCCESS! ")
    print("========================================")
    print("- Executable code generated at: outputs/cli_generated_app/")
    print("- Full JSON configuration saved at: outputs/compiled_config.json")
    print("========================================")

if __name__ == "__main__":
    main()
