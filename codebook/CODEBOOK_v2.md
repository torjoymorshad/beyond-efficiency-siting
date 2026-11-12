# Codebook v2 — Korean data-center community concerns

Version 2.0 (replaces the 15-category round-0 scheme). Unit of coding: one
document (news article, council minute item, petition, civil complaint, press
release).

## Core rule: a mention is not a concern

Code a Layer-1 concern as **1** only when the document attributes a worry,
objection, complaint or demand about that impact to an identifiable
stakeholder (residents, a civic group, a council, a municipality, etc.),
whether quoted or reported. Code **0** when the impact is only described as a
project fact ("80 MW facility", "cooling towers on the roof"), when it is
the journalist's own background, or when a stakeholder says the impact is
*not* a problem.

Test sentence: *"Who is worried about this, and is that worry stated or
reported in the document?"* If you cannot name the stakeholder, code 0.

The round-0 study showed one coder labelling every mentioned impact as a
concern (all 28 category-level disagreements were one-directional). This rule
and the calibration round exist to remove that threshold gap.

## Layer 1 — concerns (multi-label, 0/1 each)

| Code | Covers | Positive example | Not positive |
|---|---|---|---|
| NOISE | cooling fans, generators, chillers, construction noise as a stated worry | 주민들은 "냉각탑 소음으로 잠을 잘 수 없을 것"이라고 우려했다 | 소음 저감 설비를 갖췄다 (company claim, no worry) |
| SAFETY_HEALTH | electromagnetic fields, fire, battery/ESS explosion, health effects | 전자파 피해 우려로 반대 집회 | 소방 설비 기준을 충족했다 |
| WATER | cooling-water use, competition for local water supply | 용수 사용량이 지역 수자원에 부담을 줄 것 | 연간 용수 사용량 ○○톤 (fact only) |
| ENERGY_GRID | electricity demand, new substations or lines, power shortage, energy fairness | 대규모 전력 사용으로 지역 전력망이 부족해진다 | 80㎿급 규모 (fact only) |
| PROXIMITY | distance to homes, schools, hospitals; land-use incompatibility | 주택과 200m 거리에 들어서는 것은 부당 | 산업단지 내 부지 (fact only) |
| CONSTRUCTION_TRAFFIC | construction damage, vibration, traffic, parking, dust | 공사로 주택 균열이 생겼다며 보상 요구 | 착공 예정일 |
| PROCEDURE | lack of information, consultation or consent; unfair permitting process | 주민 설명회 없이 허가가 났다 | 건축위원회 심의를 거쳤다 (fact only) |
| LOCAL_BENEFIT | few local jobs, tax or compensation, benefit-sharing demands | 고용 효과는 크지 않다며 유치 반대 | 일자리 ○○개 창출 기대 (promoter claim) |

## Layer 2 — document descriptors (one value each)

* **STANCE** (towards the facility, by the main stakeholder voices): OPPOSE · SUPPORT · MIXED · NONE
* **EVENT**: ANNOUNCEMENT · PERMIT_DECISION · LEGAL_APPEAL · PROTEST_OR_PETITION · CANCELLATION_OR_SUSPENSION · POLICY_OR_RULE · CONSULTATION_MEETING · OTHER
* **SPEAKER** (stakeholder voicing the coded concerns; if none, JOURNALIST_ONLY): RESIDENTS · CIVIC_GROUP · LOCAL_COUNCIL · MUNICIPALITY · DEVELOPER · CENTRAL_GOVT · JOURNALIST_ONLY

Layer 2 replaces round-0 topic/event codes (OPPOSITION, PERMITTING, POLICY,
PROJECT_ANNOUNCEMENT, PROJECT_CANCELLATION), which were not concerns.

## Other fields

* `evidence_span`: paste the shortest phrase that justifies each positive concern.
* `uncertain(1)`: mark 1 if you were unsure about any field; do not discuss with the other coder.

## Mapping from round-0 categories

NOISE→NOISE; SAFETY→SAFETY_HEALTH; WATER→WATER; ENERGY→ENERGY_GRID;
LOCATION→PROXIMITY; CONSTRUCTION, TRANSPORT→CONSTRUCTION_TRAFFIC;
PARTICIPATION, GOVERNANCE→PROCEDURE; EMPLOYMENT→LOCAL_BENEFIT;
OPPOSITION→STANCE=OPPOSE; PERMITTING→EVENT=PERMIT_DECISION;
POLICY→EVENT=POLICY_OR_RULE; PROJECT_ANNOUNCEMENT→EVENT=ANNOUNCEMENT;
PROJECT_CANCELLATION→EVENT=CANCELLATION_OR_SUSPENSION.
