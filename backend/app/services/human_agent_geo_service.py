# services/human_agent_geo_service.py

class HumanAgentGeoService:

    @staticmethod
    def add_human_agent_location(
        redis_client,
        company_id,
        agent_id,
        longitude,
        latitude
    ):
        key = f"company:{company_id}:human_agents_geo"

        redis_client.geoadd(
            key,
            [longitude, latitude, str(agent_id)]
        )

    @staticmethod
    def find_nearest_human_agents(
        redis_client,
        company_id,
        longitude,
        latitude,
        radius_km=10
    ):
        key = f"company:{company_id}:human_agents_geo"

        return redis_client.georadius(
            key,
            longitude,
            latitude,
            radius_km,
            unit="km",
            withdist=True
        )

# app/services/human_agent_geo_service.py

class HumanAgentGeoService:

    @staticmethod
    def get_best_agent(db, company_id: str, language: str = None):
        query = db.query(HumanAgent).filter(
            HumanAgent.company_id == company_id,
            HumanAgent.status == "available"
        )

        if language:
            query = query.filter(HumanAgent.languages.any(language))

        return query.order_by(
            HumanAgent.max_concurrent_calls.asc()
        ).first()