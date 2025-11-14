from rest_framework.exceptions import APIException


class BadRequestException(APIException):

    def __init__(self, detail):
        super().__init__(detail)
        self.status_code = 400
