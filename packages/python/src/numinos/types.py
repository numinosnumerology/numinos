"""Shapes of the documented results, for type checkers and editors.

They describe full mode. With ``compact=True`` the API shortens field names
(``reduced`` becomes ``r``), so these types do not apply.
"""

from typing import Dict, List, Optional, TypedDict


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


class KarmicDebt(TypedDict):
    number: int
    #: Where the debt was found: Life Path, Birthday, Soul Urge or Expression.
    source: str
    reducesTo: int


class KarmicDebtResult(TypedDict):
    hasKarmicDebt: bool
    debts: List[KarmicDebt]
    lifePath: int


class MasterNumber(TypedDict):
    number: int
    #: Where it was found: the Life Path or the Expression (Destiny).
    source: str


class MasterNumbersResult(TypedDict):
    masters: List[MasterNumber]
    lifePath: int
    expression: int


class SimpleGematria(TypedDict):
    total: int


class CharValue(TypedDict):
    char: str
    value: int


class HebrewGematria(TypedDict):
    total: int
    breakdown: List[CharValue]


class GematriaResult(TypedDict):
    #: None when the text has no Hebrew letters.
    hebrew: Optional[HebrewGematria]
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


class FullProfileResult(TypedDict):
    """Each block is the result of the single endpoint of that name."""

    lifePath: LifePathResult
    destiny: NameResult
    soulUrge: NameResult
    personality: NameResult
    chaldean: NameResult
    birthday: BirthdayResult
    personalYear: PersonalYearResult
    karmicDebt: KarmicDebtResult
    masterNumbers: MasterNumbersResult
    loShuGrid: LoShuGridResult
    pinnacles: PinnaclesResult


# --- Astrology. Times are ISO 8601 in UTC, angles are degrees from 0 to 360. ---


class _PlanetDistance(TypedDict, total=False):
    #: Distance from the Earth. The API leaves it out for the Sun.
    distanceAu: float


class PlanetPosition(_PlanetDistance):
    #: ``Sun`` to ``Pluto``.
    body: str
    longitude: float
    latitude: float
    retrograde: bool
    #: ``Aries`` to ``Pisces``.
    sign: str
    #: Degrees into the sign, 0 to 30.
    signDegree: float


class LunarNodes(TypedDict):
    rahu: float
    ketu: float


class Nakshatra(TypedDict):
    #: Starts at 0: 0 is Ashwini, 26 is Revati.
    index: int
    name: str
    ruler: str
    deity: str
    pada: int


class MoonNakshatra(Nakshatra):
    moonLongitudeSidereal: float
    moonLongitudeTropical: float


class Tithi(TypedDict):
    #: Starts at 1: 1 to 15 are the waxing half, 16 to 30 the waning half.
    index: int
    name: str
    paksha: str
    fraction: float


class SunTimes(TypedDict):
    """All None where the sun does not rise or set that day."""

    sunrise: Optional[str]
    sunset: Optional[str]
    nextSunrise: Optional[str]
    dayLengthHours: Optional[float]


class Location(TypedDict):
    latitude: float
    longitude: float


class Ayanamsa(TypedDict):
    name: str
    degrees: float
    description: str


class Preferences(TypedDict):
    ayanamsaName: str
    houseSystem: str
    nodeType: str


#: Read the true node with ``result["nodes"]["true"]``.
NodePositions = TypedDict("NodePositions", {"mean": LunarNodes, "true": LunarNodes})


class MoonPhase(TypedDict):
    phaseName: str
    phaseAngle: float
    illumination: float
    fraction: float
    daysIntoLunation: float
    nextNewMoon: str
    nextFullMoon: str


class Houses(TypedDict):
    """Sidereal longitudes. ``cusps`` holds houses 1 to 12."""

    system: str
    ascendant: float
    midheaven: float
    cusps: List[float]


class EphemerisResult(TypedDict):
    timestampUtc: str
    location: Location
    ayanamsa: Ayanamsa
    preferences: Preferences
    tropical: List[PlanetPosition]
    sidereal: List[PlanetPosition]
    nodes: NodePositions
    nakshatra: MoonNakshatra
    phase: MoonPhase
    tithi: Tithi
    houses: Houses
    sunTimes: SunTimes
    precision: str
    engineVersion: str


class TimeSpan(TypedDict):
    start: str
    end: str


class Vara(TypedDict):
    #: Starts at 0, which is Sunday.
    index: int
    name: str
    lord: str


class Yoga(TypedDict):
    #: Starts at 0.
    index: int
    name: str
    fraction: float


class Karana(TypedDict):
    #: Starts at 0.
    index: int
    name: str


class Hora(TypedDict):
    planetaryHour: str
    hourIndex: int
    isDay: bool


class Kaalas(TypedDict):
    rahu: Optional[TimeSpan]
    yamaganda: Optional[TimeSpan]
    gulika: Optional[TimeSpan]
    abhijit: Optional[TimeSpan]


class PanchangaResult(SunTimes):
    vara: Vara
    tithi: Tithi
    nakshatra: Nakshatra
    yoga: Yoga
    karana: Karana
    #: None at night, and where the sun does not rise or set that day.
    hora: Optional[Hora]
    kaalas: Kaalas
    note: str


class Ascendant(TypedDict):
    longitude: float
    sign: str
    element: str
    modality: str
    lord: str


class Midheaven(TypedDict):
    longitude: float
    sign: str


class Placement(TypedDict):
    body: str
    longitude: float
    sign: str
    signDegree: float
    #: 1 to 12.
    house: int
    retrograde: bool
    #: Starts at 0, as in ``Nakshatra["index"]``.
    nakshatra: int
    pada: int


class ChartD1Result(TypedDict):
    """Sidereal (Vedic) chart."""

    available: bool
    ascendant: Ascendant
    midheaven: Midheaven
    houseSystem: str
    placements: List[Placement]
    #: The bodies in each house, under the keys ``"1"`` to ``"12"``.
    houseOccupancy: Dict[str, List[str]]
    dominantElement: str
    dominantModality: str
    note: str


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
