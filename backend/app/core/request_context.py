from contextvars import ContextVar

request_id_context = ContextVar("request_id", default=None)
company_id_context = ContextVar("company_id", default=None)
domain_id_context = ContextVar("domain_id", default=None)
call_session_context = ContextVar("call_session_id", default=None)