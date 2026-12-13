from __future__ import annotations

from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login: str) -> None:
        self.storage: Optional[IAccountDataSource] = None
        self.login = login
        self.active_session: Optional[int] = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    def withdraw(self, amount: float) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.withdraw(self.login, self.active_session, amount)
        if response.code in (
            OperationResponse.CONNECTION_ERROR,
            OperationResponse.NOT_LOGGED,
        ):
            return OperationResponse(response.code)
        if response.code == OperationResponse.INCORRECT_SESSION:
            return OperationResponse.INCORRECT_SESSION_RESPONSE
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code in (OperationResponse.NO_MONEY, OperationResponse.SUCCEED):
            if isinstance(response.body, float):
                return response
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def deposit(self, amount: float) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.deposit(self.login, self.active_session, amount)
        if response.code in (
            OperationResponse.CONNECTION_ERROR,
            OperationResponse.NOT_LOGGED,
        ):
            return OperationResponse(response.code)
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code == OperationResponse.SUCCEED and isinstance(
            response.body, float
        ):
            return response
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def get_balance(self) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.get_balance(self.login, self.active_session)
        if response.code in (
            OperationResponse.CONNECTION_ERROR,
            OperationResponse.NOT_LOGGED,
        ):
            return OperationResponse(response.code)
        if response.code == OperationResponse.INCORRECT_SESSION:
            return OperationResponse.INCORRECT_SESSION_RESPONSE
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code == OperationResponse.SUCCEED and isinstance(
            response.body, float
        ):
            return response
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def init_data_storage(self, accounts_data: IAccountDataSource) -> None:
        self.storage = accounts_data
