from pydantic import BaseModel, Field

class ReportMetric(BaseModel):
    name: str
    value: int = Field(ge=0)

class ReportSection(BaseModel):
    title: str
    metrics: list[ReportMetric]

class OrganizationReport(BaseModel):
    sections: list[ReportSection]
    generated_at: str
