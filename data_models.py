import dataclasses
from dataclasses import dataclass


@dataclass
class UserData:
    name: str
    surname: str
    email: str
    date_of_birth: str
    phone_number: str

    def __post_init__(self) -> None:
        for field in dataclasses.fields(self):
            field_value = getattr(self, field.name)
            if not isinstance(field_value, str) or not field_value.strip():
                raise ValueError(f"Field {field.name} must be a non-empty string")
