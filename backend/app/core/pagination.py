class Pagination:

    @staticmethod
    def paginate(page: int = 1, limit: int = 20):
        offset = (page - 1) * limit
        return {
            "page": page,
            "limit": limit,
            "offset": offset
        }