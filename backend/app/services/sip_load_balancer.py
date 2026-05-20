class SipLoadBalancer:

    @staticmethod
    def weighted_round_robin(providers: list):
        sorted_providers = sorted(
            providers,
            key=lambda provider: (
                provider.get("active_calls", 0),
                provider.get("cost_per_minute", 0),
                provider.get("priority_order", 999)
            )
        )

        return sorted_providers[0] if sorted_providers else None