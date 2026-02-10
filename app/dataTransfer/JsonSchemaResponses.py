from typing import List
from pydantic import dataclasses

class Config:
    arbitrary_types_allowed = True


@dataclasses.dataclass(config=Config)
class Reference:
    href: str
    rel: str


@dataclasses.dataclass(config=Config)
class Field:
    info: str
    name: str
    type: str
    required: bool


@dataclasses.dataclass(config=Config)
class Action: 
    name: str
    method: str
    href: str
    fields: List[Field]


@dataclasses.dataclass(config=Config)
class JsonSchema:
    links: List[Reference]
    actions: List[Action]
    properties: object
