class ResponseBuilder:

    @staticmethod
    def success(data=None, message="Success"):
        return {
            "success": True,
            "message": message,
            "data": data
        }

    @staticmethod
    def error(message="Something went wrong"):
        return {
            "success": False,
            "message": message
        }