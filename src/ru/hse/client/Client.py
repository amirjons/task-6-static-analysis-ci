from __future__ import annotations

from typing import Optional

from ru.hse.Account import Account
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.ApiClient import ApiClient


class Client:
    def __init__(self, auth_source, data_source) -> None:
        if isinstance(auth_source, str) and data_source is None:
            api_client = ApiClient(auth_source)
            self.account_manager = AccountManager(api_client, api_client)
        else:
            self.account_manager = AccountManager(auth_source, data_source)

    def register(self, login: str, password: str) -> Optional[Account]:
        previous_count = len(self.account_manager.get_exceptions())
        account = self.account_manager.register(login, password)
        if account is None:
            self._raise_expected_exception(
                previous_count,
                {
                    OperationResponse.NULL_ARGUMENT,
                    OperationResponse.ALREADY_INITIATED,
                    OperationResponse.UNDEFINED_ERROR,
                    OperationResponse.CONNECTION_ERROR,
                },
            )
        return account

    def login(self, login: str, password: str) -> Optional[Account]:
        previous_count = len(self.account_manager.get_exceptions())
        account = self.account_manager.login(login, password)
        if account is None:
            self._raise_expected_exception(
                previous_count,
                {
                    OperationResponse.NULL_ARGUMENT,
                    OperationResponse.UNDEFINED_ERROR,
                    OperationResponse.CONNECTION_ERROR,
                    OperationResponse.ALREADY_LOGGED,
                    OperationResponse.NO_USER_INCORRECT_PASSWORD,
                },
            )
        return account

    def logout(self, account: Optional[Account]) -> bool:
        previous_count = len(self.account_manager.get_exceptions())
        result = self.account_manager.logout(account)
        if not result:
            self._raise_expected_exception(
                previous_count,
                {
                    OperationResponse.UNDEFINED_ERROR,
                    OperationResponse.NULL_ARGUMENT,
                    OperationResponse.NOT_LOGGED,
                    OperationResponse.INCORRECT_SESSION,
                    OperationResponse.CONNECTION_ERROR,
                },
            )
        return result

    def _raise_expected_exception(self, previous_count: int, codes: set[int]) -> None:
        errors = list(self.account_manager.get_exceptions())[previous_count:]
        for error in errors:
            if error.response.code in codes:
                raise error
            print(error)

    @staticmethod
    def get_balance(account: Account) -> float:
        return Client._read_account_response(account.get_balance())

    @staticmethod
    def withdraw(account: Account, amount: float) -> float:
        return Client._read_account_response(account.withdraw(amount))

    @staticmethod
    def deposit(account: Account, amount: float) -> float:
        return Client._read_account_response(account.deposit(amount))

    @staticmethod
    def _read_account_response(response: OperationResponse) -> float:
        if response.code == OperationResponse.SUCCEED:
            return response.body
        if response.code == OperationResponse.INCORRECT_RESPONSE:
            print(response)
            return float("nan")
        raise OperationException(response)
