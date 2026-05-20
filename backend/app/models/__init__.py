from app.models.user import User
from app.models.user_profile import UserProfile
from app.models.role import Role
from app.models.permission import Permission
from app.models.role_permission import RolePermission
from app.models.user_role import UserRole
from app.models.refresh_token import RefreshToken
from app.models.login_history import LoginHistory
from app.models.otp_log import OtpLog
from app.models.device_session import DeviceSession

from app.models.company import (
    Company,
    CompanySettings,
    CompanyWorkingHours,
    CompanyLanguage,
    CompanySubscriptionPlan,
    CompanyVoiceSettings
)
from app.models.company_subscription import CompanySubscription
from app.models.plan import Plan
from app.models.plan_feature import PlanFeature

from app.models.customer import Customer
from app.models.customer_note import CustomerNote
from app.models.customer_blacklist import CustomerBlacklist

from app.models.campaign import Campaign
from app.models.campaign_lead import CampaignLead
from app.models.campaign_result import CampaignResult

from app.models.call import Call

from app.models.ai_agent import AiAgent
from app.models.conversation_session import ConversationSession
from app.models.conversation_turn import ConversationTurn
from app.models.kb_version import KnowledgeBaseVersion
from app.models.knowledge_base import KnowledgeBase

from app.models.domain import Domain, DomainAgent, CompanyDomain, CompanyDomainConfig
from app.models.company_domain_override import CompanyDomainOverride
from app.models.domain_templates import (
    PromptTemplate, FAQTemplate, RuleTemplate, ProductTemplate, EscalationTemplate
)

from app.models.sip_provider import SipProvider
from app.models.company_sip_number import CompanySipNumber
from app.models.sip_extras import SipProviderCredential, SipFailoverRule

from app.models.worker_node import WorkerNode
from app.models.routing import CallQueue, WorkerAssignment

from app.models.company_api_key import CompanyApiKey
from app.models.company_webhook import CompanyWebhook
from app.models.activity_log import ActivityLog
from app.models.company_audit_log import CompanyAuditLog  # FIX 7
from app.models.ip_whitelist import IpWhitelist

from app.models.company_usage_log import CompanyUsageLog
from app.models.company_feature_flag import CompanyFeatureFlag
from app.models.company_health_status import CompanyHealthStatus
from app.models.company_kill_switch_log import CompanyKillSwitchLog
from app.models.company_rate_limit import CompanyRateLimit

from app.models.webhook_log import WebhookLog
from app.models.webhook_retry_log import WebhookRetryLog
from app.models.webhook_subscription import WebhookSubscription

from app.models.admin_profile import AdminProfile
from app.models.company_branch import CompanyBranch
from app.models.payment import Payment
from app.models.billing_invoice import BillingInvoice
from app.models.billing import BillingUsage

from app.models.background_task import BackgroundTask

from app.models.notification import Notification
from app.models.email_log import EmailLog
from app.models.sms_log import SmsLog
from app.models.push_notification_log import PushNotificationLog

# Admin Panel Models
from app.models.admin_user import AdminUser
from app.models.company_profile import CompanyProfile
from app.models.company_customer import CompanyCustomer
from app.models.ai_call_log import AICallLog
from app.models.crm_integration import CRMIntegration
from app.models.daily_report import DailyReport

# FAANG Working Hours Module
from app.models.working_hours import WorkingHours, WorkingHourSlot
from app.models.holiday import CompanyHoliday
from app.models.override import WorkingHourOverride
