"""Candidate regions and Korean place-name dictionaries used for
geographic attribution of documents and for dispute grouping.

Edit SITES to add neighbourhood/site names as new disputes are found.
"""
REGIONS = {
    # region_id: (display name, Korean aliases)
    "CHEONAN":   ("Cheonan",          ["천안"]),
    "GIMHAE":    ("Gimhae",           ["김해"]),
    "DAEGU":     ("Daegu",            ["대구"]),
    "GIMPO":     ("Gimpo",            ["김포"]),
    "GOYANG":    ("Goyang",           ["고양", "일산"]),
    "YONGIN":    ("Yongin",           ["용인"]),
    "INCHEON":   ("Incheon",          ["인천"]),
    "GEUMCHEON": ("Seoul Geumcheon-gu", ["금천구", "금천", "독산동", "가산동"]),
    "MUAN":      ("Muan",             ["무안"]),
    "CHUNCHEON": ("Chuncheon",        ["춘천"]),
}

# dispute (site-level) dictionary: dispute_id -> (region_id, site keywords)
SITES = {
    "GIMPO_GURAE":     ("GIMPO",     ["구래동", "구래"]),
    "GOYANG_DEOGI":    ("GOYANG",    ["덕이동", "덕이"]),
    "GOYANG_SIKSA":    ("GOYANG",    ["식사동", "식사"]),
    "YONGIN_JUKJEON":  ("YONGIN",    ["죽전"]),
    "INCHEON_DOHWA":   ("INCHEON",   ["도화동", "도화"]),
    "MUAN_ORYONG":     ("MUAN",      ["오룡"]),
    "GEUMCHEON_DOKSAN":("GEUMCHEON", ["독산"]),
    "GIMHAE_NHN":      ("GIMHAE",    ["NHN", "엔에이치엔"]),
    "CHEONAN_JIKSAN":  ("CHEONAN",   ["직산"]),
    "CHUNCHEON_GAK":   ("CHUNCHEON", ["각 춘천", "네이버"]),
}

DC_TERMS = ["데이터센터", "데이터 센터", "IDC", "인터넷데이터센터", "AI 데이터센터", "AI데이터센터"]
