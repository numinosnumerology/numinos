"""Shapes of the documented results, for type checkers and editors.

They describe full mode. With ``compact=True`` the API shortens field names
(``reduced`` becomes ``r``), so these types do not apply.
"""

from typing import Any, Dict, List, Optional, TypedDict


class DateBreakdown(TypedDict):
    year: int
    month: int
    day: int


class LifePathResult(TypedDict):
    reduced: int
    #: True when the reduction stopped at 11, 22, 33 or 44.
    master: bool
    breakdown: DateBreakdown


class LetterValue(TypedDict):
    letter: str
    value: int


class NameResult(TypedDict):
    total: int
    reduced: int
    master: bool
    breakdown: List[LetterValue]


class BirthdayResult(TypedDict):
    day: int
    reduced: int
    master: bool


class PersonalYearBreakdown(TypedDict):
    birthMonth: int
    birthDay: int
    currentYear: int


class PersonalYearResult(TypedDict):
    personalYear: int
    master: bool
    universalYear: int
    breakdown: PersonalYearBreakdown


class KarmicDebtResult(TypedDict):
    hasKarmicDebt: bool
    debts: List[int]
    lifePath: int


class MasterNumbersResult(TypedDict):
    masters: List[int]
    lifePath: int
    expression: int


class SimpleGematria(TypedDict):
    total: int


class GematriaResult(TypedDict):
    #: None when the text has no Hebrew letters.
    hebrew: Optional[Dict[str, Any]]
    simple: SimpleGematria
    digitalRoot: int


class LoShuCell(TypedDict):
    number: int
    count: int
    present: bool


class LoShuGridResult(TypedDict):
    counts: Dict[str, int]
    grid: List[List[LoShuCell]]


class VortexResult(TypedDict):
    root: int
    circuit: List[int]
    threeSixNine: bool


class LifeCycle(TypedDict):
    number: int
    startAge: int
    #: None for the last cycle, which has no end.
    endAge: Optional[int]


class PinnaclesResult(TypedDict):
    pinnacles: List[LifeCycle]
    challenges: List[LifeCycle]
    lifePath: int


# --- Agent payments. The API marks no response field as required, so neither do we. ---


class RechargeOptionInfo(TypedDict):
    id: str
    cents: int
    label: str
    calls: int


class AgentBalance(TypedDict, total=False):
    agent_key_status: str
    balance_cents: int
    calls_remaining: int
    free_calls_remaining: int
    total_calls_available: int
    spending_limit_cents: int
    period_spent_cents: int
    auto_recharge: bool
    auto_recharge_amount_cents: int
    last_recharge_at: Optional[str]
    per_call_cost_cents: int
    recharge_options: List[RechargeOptionInfo]


class RechargeResult(TypedDict, total=False):
    success: bool
    message: str
    amount_cents: int
    calls_added: int
    new_balance_cents: int
    calls_available: int
    receipt_url: str
    payment_intent_id: str
    limit_exceeded: bool
    spending_limit_cents: int
    period_spent_cents: int
    balance_endpoint: str


class PaymentStatus(TypedDict, total=False):
    payment_intent_id: str
    status: str
    amount_cents: int
    service: str
    stripe_payment_intent_id: str
    receipt_url: str
    error_message: str
    created_at: str
