"""Codebook v2 category lists (see codebook/CODEBOOK_v2.md for definitions)."""
# Layer 1 — concerns: coded 1 ONLY when the document attributes a worry,
# objection or demand about this impact to an identifiable stakeholder.
CONCERNS = ["NOISE", "SAFETY_HEALTH", "WATER", "ENERGY_GRID", "PROXIMITY",
            "CONSTRUCTION_TRAFFIC", "PROCEDURE", "LOCAL_BENEFIT"]
# Layer 2 — document descriptors (single choice each)
STANCE = ["OPPOSE", "SUPPORT", "MIXED", "NONE"]
EVENT = ["ANNOUNCEMENT", "PERMIT_DECISION", "LEGAL_APPEAL", "PROTEST_OR_PETITION",
         "CANCELLATION_OR_SUSPENSION", "POLICY_OR_RULE", "CONSULTATION_MEETING", "OTHER"]
SPEAKER = ["RESIDENTS", "CIVIC_GROUP", "LOCAL_COUNCIL", "MUNICIPALITY", "DEVELOPER",
           "CENTRAL_GOVT", "JOURNALIST_ONLY"]
# Mapping of round-0 (first submission) categories to codebook v2
ROUND0_MAP = {"NOISE": "NOISE", "SAFETY": "SAFETY_HEALTH", "WATER": "WATER",
              "ENERGY": "ENERGY_GRID", "LOCATION": "PROXIMITY",
              "CONSTRUCTION": "CONSTRUCTION_TRAFFIC", "TRANSPORT": "CONSTRUCTION_TRAFFIC",
              "PARTICIPATION": "PROCEDURE", "GOVERNANCE": "PROCEDURE",
              "EMPLOYMENT": "LOCAL_BENEFIT", "OPPOSITION": "layer2:STANCE=OPPOSE",
              "PERMITTING": "layer2:EVENT=PERMIT_DECISION", "POLICY": "layer2:EVENT=POLICY_OR_RULE",
              "PROJECT_ANNOUNCEMENT": "layer2:EVENT=ANNOUNCEMENT",
              "PROJECT_CANCELLATION": "layer2:EVENT=CANCELLATION_OR_SUSPENSION"}
