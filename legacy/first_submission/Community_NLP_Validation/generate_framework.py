
from graphviz import Digraph

dot = Digraph("AI_Data_Center_Framework")
dot.attr(
    rankdir="TB",
    bgcolor="white",
    dpi="300",
    nodesep="0.7",
    ranksep="0.9",
    labelloc="t",
    label="Proposed Socio-Technical Framework for AI Data Center Siting in South Korea",
    fontsize="19",
    fontname="Arial",
    fontcolor="#17365D"
)

dot.attr(
    "node",
    shape="box",
    style="rounded,filled",
    fontname="Arial",
    fontsize="12",
    margin="0.25,0.20",
    color="#24476B",
    penwidth="1.4"
)

dot.attr(
    "edge",
    color="#476581",
    fontsize="10",
    fontname="Arial",
    arrowsize="0.8",
    penwidth="1.5"
)

# 1. Environmental and infrastructure assessment
dot.node(
    "ENV",
    "1. Environmental & Infrastructure Assessment\n"
    "Electricity demand | Carbon emissions\n"
    "Water availability | Grid capacity\n"
    "Output: Location-level indicators\n"
    "[PROPOSED; LIMITED PROXY PILOT]",
    fillcolor="#E5F0FA"
)

# 2. Korean-language NLP
dot.node(
    "NLP",
    "2. Korean-Language NLP\n"
    "News | Petitions | Local documents\n"
    "Concern classification | Source attribution\n"
    "Output: Documented concerns + provenance\n"
    "[PRELIMINARY CLASSIFICATION PILOT]",
    fillcolor="#E3F3EB"
)

# Place the first two components side by side
with dot.subgraph() as s:
    s.attr(rank="same")
    s.node("ENV")
    s.node("NLP")

# Evidence integration
dot.node(
    "VALID",
    "Evidence Validation & Geographic Alignment\n"
    "Source reliability | Location matching\n"
    "Annotation quality | Uncertainty\n"
    "[PROPOSED INTEGRATION]",
    fillcolor="#F0EDF9"
)

# 3. Multi-objective optimization
dot.node(
    "OPT",
    "3. Multi-Objective Optimization\n"
    "Environmental + Infrastructure + Community criteria\n"
    "Pareto dominance | Sensitivity analysis\n"
    "[THREE-CITY PILOT; SOCIAL SCORES HYPOTHETICAL]",
    fillcolor="#FFF0D9"
)

# 4. Explainable decision support
dot.node(
    "XAI",
    "4. Explainable Decision Support\n"
    "& Participatory Governance\n"
    "Transparent trade-offs | Stakeholder review\n"
    "[PROPOSED; RULE-BASED EXPLANATIONS ONLY]",
    fillcolor="#E5F0FA"
)

# Stakeholder feedback
dot.node(
    "FEEDBACK",
    "Stakeholder Feedback & Model Revision\n"
    "Review assumptions | Revise criteria\n"
    "[FUTURE VALIDATION]",
    fillcolor="#FCE8E6"
)

# Connections with descriptive labels
dot.edge(
    "ENV",
    "VALID",
    label="Environmental indicators"
)

dot.edge(
    "NLP",
    "VALID",
    label="Community evidence"
)

dot.edge(
    "VALID",
    "OPT",
    label="Evidence prepared for integration (proposed)"
)

dot.edge(
    "OPT",
    "XAI",
    label="Pareto alternatives + trade-offs"
)

dot.edge(
    "XAI",
    "FEEDBACK",
    label="Stakeholder interpretation"
)

# Dashed feedback connection
dot.edge(
    "FEEDBACK",
    "VALID",
    label="Proposed feedback loop",
    style="dashed",
    constraint="false",
    color="#B45353"
)

# Export PNG, PDF and SVG
for file_format in ["png", "pdf", "svg"]:
    dot.format = file_format
    dot.render(
        filename="AI_Data_Center_Framework_Improved",
        cleanup=True
    )

print("Improved framework diagram generated successfully!")

