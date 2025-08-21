from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class Request(_message.Message):
    __slots__ = ("logical_clock", "deposit", "withdraw", "query", "propagate_deposit", "propagate_withdraw")
    LOGICAL_CLOCK_FIELD_NUMBER: _ClassVar[int]
    DEPOSIT_FIELD_NUMBER: _ClassVar[int]
    WITHDRAW_FIELD_NUMBER: _ClassVar[int]
    QUERY_FIELD_NUMBER: _ClassVar[int]
    PROPAGATE_DEPOSIT_FIELD_NUMBER: _ClassVar[int]
    PROPAGATE_WITHDRAW_FIELD_NUMBER: _ClassVar[int]
    logical_clock: LogicalClock
    deposit: DepositRequest
    withdraw: WithdrawRequest
    query: QueryRequest
    propagate_deposit: PropagateDepositRequest
    propagate_withdraw: PropagateWithdrawRequest
    def __init__(self, logical_clock: _Optional[_Union[LogicalClock, _Mapping]] = ..., deposit: _Optional[_Union[DepositRequest, _Mapping]] = ..., withdraw: _Optional[_Union[WithdrawRequest, _Mapping]] = ..., query: _Optional[_Union[QueryRequest, _Mapping]] = ..., propagate_deposit: _Optional[_Union[PropagateDepositRequest, _Mapping]] = ..., propagate_withdraw: _Optional[_Union[PropagateWithdrawRequest, _Mapping]] = ...) -> None: ...

class Response(_message.Message):
    __slots__ = ("deposit_response", "withdraw_response", "query_response")
    DEPOSIT_RESPONSE_FIELD_NUMBER: _ClassVar[int]
    WITHDRAW_RESPONSE_FIELD_NUMBER: _ClassVar[int]
    QUERY_RESPONSE_FIELD_NUMBER: _ClassVar[int]
    deposit_response: DepositResponse
    withdraw_response: WithdrawResponse
    query_response: QueryResponse
    def __init__(self, deposit_response: _Optional[_Union[DepositResponse, _Mapping]] = ..., withdraw_response: _Optional[_Union[WithdrawResponse, _Mapping]] = ..., query_response: _Optional[_Union[QueryResponse, _Mapping]] = ...) -> None: ...

class LogicalClock(_message.Message):
    __slots__ = ("clock",)
    CLOCK_FIELD_NUMBER: _ClassVar[int]
    clock: int
    def __init__(self, clock: _Optional[int] = ...) -> None: ...

class DepositRequest(_message.Message):
    __slots__ = ("money", "customer_request_id")
    MONEY_FIELD_NUMBER: _ClassVar[int]
    CUSTOMER_REQUEST_ID_FIELD_NUMBER: _ClassVar[int]
    money: int
    customer_request_id: int
    def __init__(self, money: _Optional[int] = ..., customer_request_id: _Optional[int] = ...) -> None: ...

class DepositResponse(_message.Message):
    __slots__ = ("result", "logical_clock")
    RESULT_FIELD_NUMBER: _ClassVar[int]
    LOGICAL_CLOCK_FIELD_NUMBER: _ClassVar[int]
    result: str
    logical_clock: LogicalClock
    def __init__(self, result: _Optional[str] = ..., logical_clock: _Optional[_Union[LogicalClock, _Mapping]] = ...) -> None: ...

class WithdrawRequest(_message.Message):
    __slots__ = ("money", "customer_request_id")
    MONEY_FIELD_NUMBER: _ClassVar[int]
    CUSTOMER_REQUEST_ID_FIELD_NUMBER: _ClassVar[int]
    money: int
    customer_request_id: int
    def __init__(self, money: _Optional[int] = ..., customer_request_id: _Optional[int] = ...) -> None: ...

class WithdrawResponse(_message.Message):
    __slots__ = ("result", "logical_clock")
    RESULT_FIELD_NUMBER: _ClassVar[int]
    LOGICAL_CLOCK_FIELD_NUMBER: _ClassVar[int]
    result: str
    logical_clock: LogicalClock
    def __init__(self, result: _Optional[str] = ..., logical_clock: _Optional[_Union[LogicalClock, _Mapping]] = ...) -> None: ...

class QueryRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class QueryResponse(_message.Message):
    __slots__ = ("balance", "logical_clock")
    BALANCE_FIELD_NUMBER: _ClassVar[int]
    LOGICAL_CLOCK_FIELD_NUMBER: _ClassVar[int]
    balance: int
    logical_clock: LogicalClock
    def __init__(self, balance: _Optional[int] = ..., logical_clock: _Optional[_Union[LogicalClock, _Mapping]] = ...) -> None: ...

class PropagateDepositRequest(_message.Message):
    __slots__ = ("money", "customer_request_id")
    MONEY_FIELD_NUMBER: _ClassVar[int]
    CUSTOMER_REQUEST_ID_FIELD_NUMBER: _ClassVar[int]
    money: int
    customer_request_id: int
    def __init__(self, money: _Optional[int] = ..., customer_request_id: _Optional[int] = ...) -> None: ...

class PropagateWithdrawRequest(_message.Message):
    __slots__ = ("money", "customer_request_id")
    MONEY_FIELD_NUMBER: _ClassVar[int]
    CUSTOMER_REQUEST_ID_FIELD_NUMBER: _ClassVar[int]
    money: int
    customer_request_id: int
    def __init__(self, money: _Optional[int] = ..., customer_request_id: _Optional[int] = ...) -> None: ...

class Event(_message.Message):
    __slots__ = ("id", "customer_request_id", "type", "logical_clock", "interface", "comment")
    ID_FIELD_NUMBER: _ClassVar[int]
    CUSTOMER_REQUEST_ID_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    LOGICAL_CLOCK_FIELD_NUMBER: _ClassVar[int]
    INTERFACE_FIELD_NUMBER: _ClassVar[int]
    COMMENT_FIELD_NUMBER: _ClassVar[int]
    id: int
    customer_request_id: int
    type: str
    logical_clock: int
    interface: str
    comment: str
    def __init__(self, id: _Optional[int] = ..., customer_request_id: _Optional[int] = ..., type: _Optional[str] = ..., logical_clock: _Optional[int] = ..., interface: _Optional[str] = ..., comment: _Optional[str] = ...) -> None: ...

class EventsResponse(_message.Message):
    __slots__ = ("events",)
    EVENTS_FIELD_NUMBER: _ClassVar[int]
    events: _containers.RepeatedCompositeFieldContainer[Event]
    def __init__(self, events: _Optional[_Iterable[_Union[Event, _Mapping]]] = ...) -> None: ...

class Empty(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...
