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

class WorkforceSummary(BaseModel):
    employees: int = Field(ge=0)
    assigned_department: int = Field(ge=0)
    assigned_manager: int = Field(ge=0)
    pending_leave: int = Field(ge=0)
    closed_attendance: int = Field(ge=0)


class StaffingRow(BaseModel):
    department: str
    employees: int = Field(ge=0)
    with_manager: int = Field(ge=0)
    without_manager: int = Field(ge=0)

class StaffingReport(BaseModel):
    items: list[StaffingRow]

class CourseCompletionRow(BaseModel):
    course_id: str
    title: str
    assigned: int = Field(ge=0)
    completed: int = Field(ge=0)

    remaining: int = Field(ge=0)

class CourseCompletionReport(BaseModel):
    items: list[CourseCompletionRow]
