from fastapi import status


class ServiceError(Exception):
    def __init__(self, msg, status_code=status.HTTP_400_BAD_REQUEST):
        self.msg = msg
        self.status_code = status_code