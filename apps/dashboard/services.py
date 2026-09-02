
class HealthCheckService:
    @staticmethod
    def check_all():
        return {
            "db": "OK",
            "redis": "OK",
            "minio": "OK",
            "ocr_service": "OK"
        }
