from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class Account(BaseModel):
    number: str
    agency: str
    balance: float = Field(ge=0.0, le=50000.0)
    limit: float = Field(ge=0.0)


class Card(BaseModel):
    number: str
    limit: float = Field(ge=0.0, le=20000.0)


class MarketingMessage(BaseModel):
    channel: Literal["whatsapp", "push", "sms"]
    content: str


class User(BaseModel):
    id: int
    name: str
    account: Account
    card: Card
    features: List[str]
    news: List[str]
    marketing_msg: Optional[MarketingMessage] = None


class UserCreate(BaseModel):
    name: Optional[str] = None
    account: Optional[Account] = None
    card: Optional[Card] = None
    features: Optional[List[str]] = None
    news: Optional[List[str]] = None


class UserUpdate(BaseModel):
    name: Optional[str] = None
    account: Optional[Account] = None
    card: Optional[Card] = None
    features: Optional[List[str]] = None
    news: Optional[List[str]] = None
    marketing_msg: Optional[MarketingMessage] = None
