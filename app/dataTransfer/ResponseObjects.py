from pydantic import BaseModel, dataclasses
from typing import List, Dict, Optional, Union
from app.dataTransfer.JsonSchemaResponses import JsonSchema

class Config:
    arbitrary_types_allowed = True

@dataclasses.dataclass(config=Config)
class ModelBaseInfo:
    modelname: str
    cached: bool

@dataclasses.dataclass(config=Config)
class ModelInfo:
    modelname: str
    label: List[str]
    tags: List[str]

@dataclasses.dataclass(config=Config)
class FoundElement:
    score: float
    label: str
    box: list

@dataclasses.dataclass(config=Config)
class ResultResponse:
    elements: List[FoundElement]
    content: Union[str, None]

