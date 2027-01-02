// Checked by `tsc`, never run: answers recorded from the live API must fit the published types.
// tests/test_types.py in the Python SDK also refuses fields the types do not declare.
import type {
  BirthdayResult, ChartD1Result, EphemerisResult, FullProfileResult, GematriaResult,
  KarmicDebtResult, LifePathResult, LoShuGridResult, MasterNumbersResult, NameResult,
  PanchangaResult, PersonalYearResult, PinnaclesResult, VortexResult,
} from 'numinos';
import answers from '../../../../benchmarks/fixtures.json' with { type: 'json' };

answers['life-path-karmic-19'].response.result satisfies LifePathResult;
answers['life-path-basic'].response.result satisfies LifePathResult;
answers['life-path-leap-day'].response.result satisfies LifePathResult;
answers['life-path-year-end'].response.result satisfies LifePathResult;
answers['life-path-year-start'].response.result satisfies LifePathResult;
answers['destiny-q-without-u'].response.result satisfies NameResult;
answers['destiny-basic'].response.result satisfies NameResult;
answers['destiny-accent-composed'].response.result satisfies NameResult;
answers['destiny-accent-decomposed'].response.result satisfies NameResult;
answers['destiny-hyphen-and-apostrophe'].response.result satisfies NameResult;
answers['destiny-typographic-apostrophe'].response.result satisfies NameResult;
answers['destiny-letter-o-slash'].response.result satisfies NameResult;
answers['soul-urge-y-as-consonant'].response.result satisfies NameResult;
answers['soul-urge-basic'].response.result satisfies NameResult;
answers['soul-urge-leading-y'].response.result satisfies NameResult;
answers['personality-basic'].response.result satisfies NameResult;
answers['chaldean-no-nine-values'].response.result satisfies NameResult;
answers['birthday-master-22'].response.result satisfies BirthdayResult;
answers['personal-year-explicit-target'].response.result satisfies PersonalYearResult;
answers['karmic-debt-13-present'].response.result satisfies KarmicDebtResult;
answers['karmic-debt-clean'].response.result satisfies KarmicDebtResult;
answers['karmic-debt-two-sources'].response.result satisfies KarmicDebtResult;
answers['karmic-debt-soul-urge'].response.result satisfies KarmicDebtResult;
answers['karmic-debt-expression'].response.result satisfies KarmicDebtResult;
answers['master-numbers-scope'].response.result satisfies MasterNumbersResult;
answers['master-numbers-44'].response.result satisfies MasterNumbersResult;
answers['gematria-hello'].response.result satisfies GematriaResult;
answers['gematria-hebrew'].response.result satisfies GematriaResult;
answers['lo-shu-grid-missing-numbers'].response.result satisfies LoShuGridResult;
answers['vortex-9-fixed-point'].response.result satisfies VortexResult;
answers['vortex-non-member'].response.result satisfies VortexResult;
answers['pinnacles-first'].response.result satisfies PinnaclesResult;
answers['full-profile-consistency'].response.result satisfies FullProfileResult;
answers['ephemeris-sun-sign'].response.result satisfies EphemerisResult;
answers['ephemeris-new-york-dst-positions'].response.result satisfies EphemerisResult;
answers['ephemeris-new-york-dst-ascendant'].response.result satisfies EphemerisResult;
answers['ephemeris-sydney-positions'].response.result satisfies EphemerisResult;
answers['ephemeris-sydney-ascendant'].response.result satisfies EphemerisResult;
answers['ephemeris-placidus-cusps'].response.result satisfies EphemerisResult;
answers['panchanga-returns-tithi'].response.result satisfies PanchangaResult;
answers['panchanga-elements'].response.result satisfies PanchangaResult;
answers['panchanga-yoga'].response.result satisfies PanchangaResult;
answers['panchanga-weekday-is-local'].response.result satisfies PanchangaResult;
answers['panchanga-weekday-bangkok'].response.result satisfies PanchangaResult;
answers['panchanga-weekday-before-sunrise'].response.result satisfies PanchangaResult;
answers['chart-d1-ascendant-present'].response.result satisfies ChartD1Result;
