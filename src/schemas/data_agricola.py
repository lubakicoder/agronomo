from pydantic import BaseModel


class SchemaData(BaseModel):
    fase: str
    cultura: str