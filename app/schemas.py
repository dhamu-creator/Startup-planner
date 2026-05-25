from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from datetime import datetime


class AnalysisRequest(BaseModel):
    idea: str
    language: Optional[str] = None
    mode: Optional[str] = "Standard"


class AnalysisResponse(BaseModel):
    id: int
    idea: str
    result: str
    language: Optional[str]
    model_used: str
    response_time_ms: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    role: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: Optional[str]
    is_active: bool
    is_admin: bool
    role: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FeedbackCreate(BaseModel):
    analysis_id: int
    rating: int
    comment: Optional[str] = None


class FeedbackResponse(BaseModel):
    id: int
    analysis_id: int
    rating: int
    comment: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AnalysisHistory(BaseModel):
    id: int
    idea: str
    result: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CheckoutSessionResponse(BaseModel):
    session_id: str
    checkout_url: str


class ApiKeyCreate(BaseModel):
    name: Optional[str] = None


class ApiKeyResponse(BaseModel):
    id: int
    name: Optional[str]
    key: str
    created_at: datetime


class ApiKeyListItem(BaseModel):
    id: int
    name: Optional[str]
    last_used_at: Optional[datetime]
    created_at: datetime
    revoked: bool

    model_config = ConfigDict(from_attributes=True)


class UsageSummary(BaseModel):
    total_analyses: int
    total_users: int
    average_latency_ms: float
    last_7_days: list[dict]


class OrganizationCreate(BaseModel):
    name: str


class OrganizationResponse(BaseModel):
    id: int
    name: str
    owner_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class InviteCreate(BaseModel):
    email: EmailStr
    role: str = "member"


class InviteResponse(BaseModel):
    id: int
    org_id: int
    email: EmailStr
    role: str
    token: str
    status: str
    expires_at: datetime
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TemplateCreate(BaseModel):
    title: str
    industry: str
    prompt: str
    org_id: Optional[int] = None


class TemplateResponse(BaseModel):
    id: int
    title: str
    industry: str
    prompt: str
    org_id: Optional[int]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CompetitiveIntelResponse(BaseModel):
    summary: str
    competitors: list[str]
    swot: dict


class WebhookCreate(BaseModel):
    url: str
    event: str = "analysis.completed"
    secret: Optional[str] = None


class WebhookResponse(BaseModel):
    id: int
    url: str
    event: str
    active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReportSection(BaseModel):
    title: str
    content: str


class ReportRequest(BaseModel):
    title: str
    sections: list[ReportSection]


class PdfExportRequest(BaseModel):
    idea: str
    analysis: str
    bmc: Optional[dict] = None
    brand: Optional[dict] = None
    financials: Optional[dict] = None
    chart_image: Optional[str] = None  # Base64 encoded chart image

