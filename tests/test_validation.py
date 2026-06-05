import pytest
from compiler.validation.engine import ValidationEngine
from compiler.schema.schemas import (
    ExecutableConfig, DatabaseSchema, APISchema, UISchema, AuthSchema, BusinessLogicSchema,
    DBTable, DBField, APIEndpoint, AuthRole
)

def test_db_api_integrity():
    # Setup invalid schema where API uses non-existent auth role
    config = ExecutableConfig(
        database_schema=DatabaseSchema(tables=[]),
        api_schema=APISchema(endpoints=[
            APIEndpoint(route="/api/test", method="GET", auth_requirements=["SuperAdmin"])
        ]),
        ui_schema=UISchema(pages=[], navigation=[]),
        auth_schema=AuthSchema(roles=[AuthRole(name="Admin", permissions=[])]),
        business_rules=BusinessLogicSchema(rules=[])
    )
    
    engine = ValidationEngine()
    result = engine.validate(config)
    
    assert not result.is_valid
    assert len(result.errors) == 1
    assert result.errors[0].layer == "Auth-API"

def test_db_foreign_key_integrity():
    config = ExecutableConfig(
        database_schema=DatabaseSchema(tables=[
            DBTable(name="Users", fields=[DBField(name="id", type="int")]),
            DBTable(name="Posts", fields=[DBField(name="user_id", type="int", references="Users.nonexistent")])
        ]),
        api_schema=APISchema(endpoints=[]),
        ui_schema=UISchema(pages=[], navigation=[]),
        auth_schema=AuthSchema(roles=[]),
        business_rules=BusinessLogicSchema(rules=[])
    )
    
    engine = ValidationEngine()
    result = engine.validate(config)
    
    assert not result.is_valid
    assert any(e.layer == "DB-Integrity" for e in result.errors)
