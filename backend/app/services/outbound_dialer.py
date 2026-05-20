import asyncio
import logging
from app.core.did_rate_limiter import DIDLimiter

logger = logging.getLogger(__name__)

try:
    import ESL
except ImportError:
    logger.warning("python-ESL not installed. FreeSWITCH outbound dialing will mock.")
    ESL = None

class ESLConnectionPool:
    _conn = None

    @classmethod
    def get(cls):
        if not ESL:
            return None
            
        if cls._conn and cls._conn.connected():
            return cls._conn

        conn = ESL.ESLconnection("freeswitch", "8021", "ClueCon")

        if not conn.connected():
            raise Exception("ESL connection failed")

        cls._conn = conn
        return conn

class OutboundDialer:
    def __init__(self):
        self.conn = ESLConnectionPool.get()

    async def dial(self, phone_number: str, call_id: str, did: str):
        # 1. PER-DID SAFETY CHECK (ATOMIC LUA)
        if not await DIDLimiter.acquire(did):
            logger.warning(f"Outbound dialer blocked: DID {did} channel limit reached.")
            return {"error": "DID concurrency limit reached"}

        try:
            cmd = f"""originate {{ignore_early_media=true,origination_uuid={call_id}}}sofia/gateway/twilio/{phone_number} &audio_fork(ws://backend:8000/ws/call/{call_id} mono 16000)"""

            if not self.conn:
                logger.info(f"MOCK DIAL: {cmd}")
                return {"status": "MOCK_SUCCESS"}

            loop = asyncio.get_event_loop()
            
            # 2. ASYNC SAFE ESL EXECUTION
            response = await loop.run_in_executor(
                None, lambda: self.conn.api(cmd)
            )

            return {"status": response.getBody()}

        except Exception as e:
            logger.error(f"Outbound dial failed for {phone_number}: {e}")
            return {"error": str(e)}

        finally:
            await DIDLimiter.release(did)
