# AI Compiler for Application Generation - Architecture

## 1. Architecture Diagram

```mermaid
graph TD
    User[User Prompt] --> UI[Next.js Dashboard]
    UI -->|POST /api/compile| Backend[FastAPI Backend]
    
    subgraph Compiler Engine
        Backend --> Stage1[Stage 1: Intent Extraction<br>& Stage 9: Ambiguity]
        Stage1 -->|Intent IR| Stage2[Stage 2: Architecture Design]
        Stage2 -->|Architecture Plan| Stage3[Stage 3: Schema Generation]
        Stage3 -->|Schemas| Stage4[Stage 4: Validation Engine]
        
        Stage4 -->|Invalid| Stage5[Stage 5: Repair Engine]
        Stage5 -->|Targeted Repair| Stage4
        
        Stage4 -->|Valid| Stage8[Stage 8: Execution Layer]
    end
    
    Stage8 -->|Generate Files| Output[Executable App: Next.js + FastAPI]
    Backend -->|Return JSON| UI
```

## 2. Compiler Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Extractor
    participant Designer
    participant SchemaGen
    participant Validator
    participant Repair
    participant Runtime

    User->>Extractor: "Build a CRM..."
    Extractor->>Extractor: Resolve Ambiguity
    Extractor->>Designer: Intent IR
    Designer->>SchemaGen: Architecture Plan
    SchemaGen->>SchemaGen: Generate DB, API, UI, Auth, Business
    SchemaGen->>Validator: Executable Config
    
    loop Validation & Repair Loop
        Validator->>Validator: Cross-Layer Checks
        alt Invalid
            Validator->>Repair: ValidationResult (Errors)
            Repair->>Repair: Targeted LLM Regeneration
            Repair->>Validator: Updated Config
        end
    end
    
    Validator->>Runtime: Validated Config
    Runtime->>User: Runnable Code + JSON Config
```

## 3. Validation & Repair Flow

The Cross-Layer Validation Engine checks:
1. DB ↔ API Consistency
2. UI ↔ API Consistency
3. Auth ↔ API Requirements
4. Business Rules ↔ Roles
5. General Database Integrity (Foreign Keys)

If `is_valid` is false, the Error Localization module identifies the layer (e.g., `UI-API`), and the Repair Engine specifically prompts the LLM to fix only the UI schema based on the valid API schema.

## 4. Runtime Design

The Execution Layer (Stage 8) transforms the JSON `ExecutableConfig` into a runnable codebase:
- Generates a `backend/main.py` using FastAPI with dynamic Pydantic models.
- Generates a `frontend/src/app/page.tsx` using Next.js displaying all UI components.
- Generates Docker configuration to run both simultaneously.

## 5. Evaluation Report & Tradeoffs

See `/evaluation/dataset.json` and `/evaluation/runner.py`.
Tradeoff profiles:
- **Fast Mode**: Uses Gemini Flash. Latency: Low. Repair capability: Medium. Quality: High.
- **Strict Mode**: Uses GPT-4o. Latency: High. Cost: High. Quality: Highest.
