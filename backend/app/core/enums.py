from enum import Enum


class SipProviderEnum(str, Enum):
    TWILIO = "twilio"
    EXOTEL = "exotel"
    PLIVO = "plivo"
    SIGNALWIRE = "signalwire"


class DomainEnum(str, Enum):
    LOAN = "loan"
    INSURANCE = "insurance"
    CREDIT_CARD = "credit_card"
    EDTECH = "edtech"
    HEALTHCARE = "healthcare"