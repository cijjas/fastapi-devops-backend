class CrudException(Exception):
    pass


class CrudNotFound(CrudException):
    status_code: int = 404


class CrudAlreadyExists(CrudException):
    status_code: int = 400
