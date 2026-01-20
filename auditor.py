from pydantic import BaseModel, Field
from typing import List

class Finding(BaseModel):
    issue: str = Field(description="Name of the vulnerability")
    severity: str = Field(description="High, Medium, or Low")
    reason: str = Field(description="Why is this a problem?")
    fixed_code: str = Field(description="The corrected version of the ENTIRE function code")

class AuditReport(BaseModel):
    vulnerabilities: List[Finding]
    markdown_summary: str = Field(description="A markdown summary of the audit, written in the requested persona style.")
