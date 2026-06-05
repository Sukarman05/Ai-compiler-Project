from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

# --- Database Schema ---
class DBField(BaseModel):
    name: str
    type: str
    is_primary: bool = False
    is_required: bool = True
    is_unique: bool = False
    references: Optional[str] = Field(None, description="Format: table.field")

class DBTable(BaseModel):
    name: str
    fields: List[DBField]
    indexes: List[str] = []

class DatabaseSchema(BaseModel):
    tables: List[DBTable]

# --- API Schema ---
class APIEndpoint(BaseModel):
    route: str
    method: str
    request_schema: Dict[str, Any] = {}
    response_schema: Dict[str, Any] = {}
    validation_rules: List[str] = []
    auth_requirements: List[str] = Field(description="Roles required, e.g., ['Admin', 'User']. Empty means public.")

class APISchema(BaseModel):
    endpoints: List[APIEndpoint]

# --- UI Schema ---
class UIComponent(BaseModel):
    type: str = Field(description="e.g., 'form', 'table', 'chart'")
    name: str
    props: Dict[str, Any] = {}
    data_source: Optional[str] = Field(None, description="API route to fetch data from")

class UIPage(BaseModel):
    path: str
    name: str
    layout: str
    components: List[UIComponent]

class UISchema(BaseModel):
    pages: List[UIPage]
    navigation: List[Dict[str, str]]

# --- Auth Schema ---
class AuthRole(BaseModel):
    name: str
    permissions: List[str]

class AuthSchema(BaseModel):
    roles: List[AuthRole]

# --- Business Logic Schema ---
class BusinessRule(BaseModel):
    name: str
    description: str
    condition: str
    action: str
    target_api_route: Optional[str] = None

class BusinessLogicSchema(BaseModel):
    rules: List[BusinessRule]

# --- Combined Executable Configuration ---
class ExecutableConfig(BaseModel):
    database_schema: DatabaseSchema
    api_schema: APISchema
    ui_schema: UISchema
    auth_schema: AuthSchema
    business_rules: BusinessLogicSchema
