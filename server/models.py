from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MetricRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    collected_at: datetime
    hostname: str = Field(min_length=1, max_length=255)
    cpu_percent: float = Field(ge=0, le=100)
    memory_percent: float = Field(ge=0, le=100)
    disk_percent: float = Field(ge=0, le=100)
    disk_used_bytes: int = Field(ge=0)
    disk_total_bytes: int = Field(gt=0)

    @field_validator("collected_at")
    @classmethod
    def timestamp_must_include_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("collected_at must include a timezone")
        return value
