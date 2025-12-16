class VoiceBaseException(Exception):
    """Base exception for V.O.I.C.E"""


class InvalidCSVException(VoiceBaseException):
    pass


class MissingColumnsException(VoiceBaseException):
    pass


class EmptyDataException(VoiceBaseException):
    pass
