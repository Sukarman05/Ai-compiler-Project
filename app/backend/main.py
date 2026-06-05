from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import time

from compiler.intent.extractor import IntentExtractor, IntentIR
from compiler.architecture.designer import ArchitectureDesigner, ArchitecturePlan
from compiler.schema.generator import SchemaGenerator
from compiler.schema.schemas import ExecutableConfig
from compiler.validation.engine import ValidationEngine, ValidationResult
from compiler.repair.agent import RepairEngine
from compiler.runtime.generator import RuntimeGenerator

app = FastAPI(title="AI Compiler for Application Generation")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CompileRequest(BaseModel):
    prompt: str

class CompileResponse(BaseModel):
    intent_ir: IntentIR
    architecture_plan: ArchitecturePlan
    executable_config: ExecutableConfig
    validation_results: ValidationResult
    metrics: dict

@app.get("/")
def read_root():
    return {"message": "AI Compiler Engine is running."}

@app.post("/api/compile", response_model=CompileResponse)
async def compile_app(request: CompileRequest):
    start_time = time.time()
    
    try:
        # Stage 1: Intent Extraction (Includes Stage 9 Ambiguity Resolution)
        extractor = IntentExtractor()
        intent_ir = extractor.extract(request.prompt)
        
        # Stage 2: Architecture Design
        designer = ArchitectureDesigner()
        arch_plan = designer.design(intent_ir)
        
        # Stage 3: Schema Generation
        schema_gen = SchemaGenerator()
        config = schema_gen.generate(arch_plan)
        
        # Stage 4: Cross-Layer Validation
        validator = ValidationEngine()
        val_result = validator.validate(config)
        
        # Stage 5: Repair Engine
        repair_count = 0
        if not val_result.is_valid:
            repair_engine = RepairEngine()
            config = repair_engine.repair(config)
            # Re-validate after repair
            val_result = validator.validate(config)
            repair_count = repair_engine.attempts_taken
            
        # Stage 8: Execution Layer
        if val_result.is_valid:
            runtime_gen = RuntimeGenerator()
            runtime_gen.generate(config)
            
        end_time = time.time()
        
        metrics = {
            "latency_seconds": round(end_time - start_time, 2),
            "repair_attempts": repair_count,
            "is_executable": val_result.is_valid
        }
            
        return CompileResponse(
            intent_ir=intent_ir,
            architecture_plan=arch_plan,
            executable_config=config,
            validation_results=val_result,
            metrics=metrics
        )
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
