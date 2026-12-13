from __future__ import annotations

import base64
from io import BytesIO
from typing import Any, ClassVar

from javaobj import load


class OperationResponse:
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    ACCOUNT_MANAGER_RESPONSE: ClassVar[OperationResponse]
    NO_USER_INCORRECT_PASSWORD_RESPONSE: ClassVar[OperationResponse]
    UNDEFINED_ERROR_RESPONSE: ClassVar[OperationResponse]
    NOT_LOGGED_RESPONSE: ClassVar[OperationResponse]
    INCORRECT_SESSION_RESPONSE: ClassVar[OperationResponse]
    SUCCEED_RESPONSE: ClassVar[OperationResponse]
    NO_MONEY_RESPONSE: ClassVar[OperationResponse]
    ENCODING_ERROR_RESPONSE: ClassVar[OperationResponse]
    ALREADY_INITIATED_RESPONSE: ClassVar[OperationResponse]
    NULL_ARGUMENT_EXCEPTION: ClassVar[OperationResponse]
    CONNECTION_ERROR_RESPONSE: ClassVar[OperationResponse]

    def __init__(self, code: int, body: Any = None) -> None:
        self.code = code
        self.body = body

    def to_result_string(self) -> str:
        result = str(self.code)
        if isinstance(self.body, OperationResponse):
            return f"{result}|3|{self.body.to_result_string()}"
        if isinstance(self.body, str):
            return f"{result}|1|{self.body}"
        if self.body is not None:
            raise TypeError("Only strings and nested responses can be serialized")
        return result

    @classmethod
    def from_string(cls, value: str) -> OperationResponse:
        try:
            parts = value.split("|", 2)
            code = int(parts[0])
            if code < 0:
                raise ValueError("Response code cannot be negative")
            if len(parts) == 1:
                return cls(code)
            if len(parts) != 3:
                raise ValueError("Response payload is incomplete")
            return cls._parse_body(code, parts[1], parts[2])
        except (ValueError, TypeError, RuntimeError) as error:
            return cls(cls.UNDEFINED_ERROR, str(error) or value)

    @classmethod
    def _parse_body(cls, code: int, mode_text: str, payload: str) -> OperationResponse:
        mode = int(mode_text)
        if mode == 1:
            return cls(code, payload)
        if mode == 2:
            return cls(code, cls._response_from_string(payload))
        if mode == 3:
            return cls(code, cls.from_string(payload))
        raise ValueError(f"Unsupported response payload mode: {mode}")

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONSE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEYS ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        message = self.code_to_error_message(self.code)
        if self.body is not None:
            return f"{message}[{self.body}]"
        return message

    @staticmethod
    def _response_from_string(value: str) -> Any:
        try:
            serialized = base64.b64decode(value, validate=True)
            java_object = load(BytesIO(serialized))
            return getattr(java_object, "value", java_object)
        except Exception as error:
            raise RuntimeError(f"Java object deserialization error: {error}") from error


OperationResponse.ACCOUNT_MANAGER_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_LOGGED
)
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE = OperationResponse(
    OperationResponse.NO_USER_INCORRECT_PASSWORD
)
OperationResponse.UNDEFINED_ERROR_RESPONSE = OperationResponse(
    OperationResponse.UNDEFINED_ERROR
)
OperationResponse.NOT_LOGGED_RESPONSE = OperationResponse(OperationResponse.NOT_LOGGED)
OperationResponse.INCORRECT_SESSION_RESPONSE = OperationResponse(
    OperationResponse.INCORRECT_SESSION
)
OperationResponse.SUCCEED_RESPONSE = OperationResponse(OperationResponse.SUCCEED)
OperationResponse.NO_MONEY_RESPONSE = OperationResponse(OperationResponse.NO_MONEY)
OperationResponse.ENCODING_ERROR_RESPONSE = OperationResponse(
    OperationResponse.ENCODING_ERROR
)
OperationResponse.ALREADY_INITIATED_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_INITIATED
)
OperationResponse.NULL_ARGUMENT_EXCEPTION = OperationResponse(
    OperationResponse.NULL_ARGUMENT
)
OperationResponse.CONNECTION_ERROR_RESPONSE = OperationResponse(
    OperationResponse.CONNECTION_ERROR
)
