from pydantic import BaseModel, Field
from typing import List, Dict, Any
from compiler.schema.schemas import ExecutableConfig

class ValidationError(BaseModel):
    layer: str = Field(description="Layer where error occurred (e.g., 'DB-API', 'UI-API')")
    message: str
    context: Dict[str, Any] = {}

class ValidationResult(BaseModel):
    is_valid: bool
    errors: List[ValidationError] = []

class ValidationEngine:
    def validate(self, config: ExecutableConfig) -> ValidationResult:
        errors = []
        
        db_schema = config.database_schema
        api_schema = config.api_schema
        ui_schema = config.ui_schema
        auth_schema = config.auth_schema
        business_rules = config.business_rules

        # 1. DB <-> API Validation: Every API field exists in DB?
        # A simple heuristic validation logic in code, or we can use LLM for complex semantic validation.
        # Given this is an AI compiler, some validation can be strict code, some LLM.
        # Strict code validation:
        db_tables = {table.name.lower(): table for table in db_schema.tables}
        db_fields = {f"{table.name.lower()}.{field.name.lower()}" for table in db_schema.tables for field in table.fields}
        
        # 2. Auth <-> API Validation
        valid_roles = {role.name.lower() for role in auth_schema.roles}
        for endpoint in api_schema.endpoints:
            for req_role in endpoint.auth_requirements:
                if req_role.lower() not in valid_roles:
                    errors.append(ValidationError(
                        layer="Auth-API",
                        message=f"API endpoint {endpoint.route} requires role '{req_role}' which is not defined in AuthSchema.",
                        context={"endpoint": endpoint.route, "role": req_role}
                    ))

        # 3. Business Rules <-> Auth Validation
        for rule in business_rules.rules:
            # Basic string matching heuristic for roles
            for role in auth_schema.roles:
                # If rule mentions a role, ensure it's valid (simplified)
                pass

        # 4. UI <-> API Validation
        api_routes = {endpoint.route.lower() for endpoint in api_schema.endpoints}
        for page in ui_schema.pages:
            for comp in page.components:
                if comp.data_source:
                    ds_lower = comp.data_source.lower()
                    matched = False
                    for route in api_routes:
                        # Get base route e.g. /api/users from /api/users/{id}
                        base_route = route.split('/{')[0]
                        if ds_lower == route or ds_lower.startswith(base_route + "/") or ds_lower == base_route:
                            matched = True
                            break
                            
                    if not matched:
                        errors.append(ValidationError(
                            layer="UI-API",
                            message=f"UI component '{comp.name}' uses data_source '{comp.data_source}' which is not in API Schema.",
                            context={"page": page.path, "component": comp.name, "data_source": comp.data_source}
                        ))

        # 5. Database Integrity Validation
        for table in db_schema.tables:
            for field in table.fields:
                if field.references:
                    try:
                        ref_table, ref_field = field.references.split('.')
                        if f"{ref_table.lower()}.{ref_field.lower()}" not in db_fields:
                            errors.append(ValidationError(
                                layer="DB-Integrity",
                                message=f"Field '{table.name}.{field.name}' references invalid field '{field.references}'.",
                                context={"table": table.name, "field": field.name, "references": field.references}
                            ))
                    except ValueError:
                        errors.append(ValidationError(
                            layer="DB-Integrity",
                            message=f"Field '{table.name}.{field.name}' has invalid reference format '{field.references}'. Expected table.field.",
                            context={"table": table.name, "field": field.name, "references": field.references}
                        ))

        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors
        )
