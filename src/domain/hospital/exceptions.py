class HospitalException(Exception):
    """Base hospital exception."""
    pass


class HospitalNotFound(HospitalException):
    """Hospital does not exist."""
    pass
