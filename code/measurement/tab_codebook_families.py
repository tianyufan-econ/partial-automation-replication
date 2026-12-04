"""The technology codebook, one row per technology family, with task counts (the rows of Tables 1 and 4).

Families and their definitions are those of the technology prompt's ontology codebook
(measure/prompts/technology_prompt.md, section 9.2; the prospective-only family is left out of the tables). Each family's emergence and diffusion periods are the ontology's historical
metadata, recorded in technology_codebook.md for the same families (family_era_table.csv); the model
never sees the dates. The task counts are those of the baseline's classification
(task_measurement.csv).

Writes the body rows only (output/results/measurement/tab_codebook_families.tex); tab_technologies.py
turns them into Tables 1 and 4.
"""
from __future__ import annotations

import re

import pandas as pd

import style

CODEBOOK = style.PKG / "measure" / "codebook"
PROMPT = style.PKG / "measure" / "prompts" / "technology_prompt.md"
DATES = CODEBOOK / "technology_codebook.md"
ERAS = CODEBOOK / "family_era_table.csv"
TASKS = style.MEASUREMENT / "data" / "task_measurement.csv"

CLASSES = [("ROB", "Robotics"), ("EQUIP", "Dedicated equipment"),
           ("SOFT", "Deterministic software"), ("AI", "Artificial intelligence")]
PROSPECTIVE_ONLY = "AI_AGENT_WORKFLOW"


def prompt_families() -> dict[str, tuple[str, str]]:
    """Label and definition of each current family, from section 9.2 of the technology prompt."""
    text = PROMPT.read_text(encoding="utf-8")
    start = text.index("## 9.2 Tier 2 families")
    m = re.search(r"\n# (?![A-D]\. )", text[start:])          # the next section after the class headings A-D
    section = text[start:start + m.start() if m else len(text)]
    out = {}
    for code, body in re.findall(r"^### `([A-Z_0-9]+)`\n(.*?)(?=^#{1,3} |\Z)", section, flags=re.S | re.M):
        lines = [ln.strip() for ln in body.strip().split("\n") if ln.strip()]
        label = lines[0].rstrip(":")
        definition = " ".join(lines[1:])
        out[code] = (label, definition[:1].upper() + definition[1:] if definition else "")
    out.pop(PROSPECTIVE_ONLY, None)                             # a prospective-only family, in no table
    return out


def family_dates() -> dict[str, tuple[str, str]]:
    text = DATES.read_text(encoding="utf-8")
    out = {}
    for code, body in re.findall(r"^### `([A-Z_0-9]+)`\n(.*?)(?=^##+ |\Z)", text, flags=re.S | re.M):
        m = re.search(r"emergence `([^`]+)`; diffusion `([^`]+)`", body)
        if m:
            out[code] = (m.group(1), m.group(2))
    return out


def period(s: str) -> str:
    return "Before 1970" if s == "PRE70" else s.replace("-", "--")


def tex(s: str) -> str:
    """Escape the few LaTeX specials that appear in the codebook prose."""
    return (s.replace("&", r"\&").replace("%", r"\%").replace("#", r"\#")
             .replace("/", "/\\allowbreak ").replace("§", r"\S"))


def main() -> None:
    families = prompt_families()
    dates = family_dates()
    eras = pd.read_csv(ERAS).set_index("tier2_family")
    assert set(families) | {PROSPECTIVE_ONLY} == set(eras.index), "prompt and era table differ"
    assert PROSPECTIVE_ONLY in PROMPT.read_text(encoding="utf-8"), "prospective family missing"
    assert set(families) <= set(dates) and PROSPECTIVE_ONLY not in dates, "dates missing for a Stage-1 family"

    tasks = pd.read_csv(TASKS, usecols=["tier2_families"], low_memory=False)
    # Count tasks, not task-subclass entries: a few tasks list the same subclass twice.
    assigned = tasks.tier2_families.dropna().str.split("|").apply(lambda f: sorted(set(f))).explode().value_counts()

    lines = []
    for i, (cls, name) in enumerate(CLASSES):
        if i:
            lines.append(r"\addlinespace")
        lines.append(rf"\multicolumn{{5}}{{@{{}}l}}{{\textbf{{{name}}}}} \\*")
        # Families in the order the production prompt lists them.
        codes = [c for c in families if eras.loc[c, "tier1_class"] == cls]
        # The agentic workflow family (PROSPECTIVE_ONLY) is not in the paper's tables: no exposure measure
        # in the paper uses it (prospective AI exposure is defined by the bottleneck alone).
        for code in codes:
            label, definition = families.get(code, ("", ""))
            if code == PROSPECTIVE_ONLY:
                label = "Agentic workflow execution"
                definition = ("Multi-step digital execution through software tools, retrieval, "
                              "routine decisions, and exception handling under routine approval. "
                              "Used only for prospective AI, never for current exposure.")
                emerged = diffused = "---"
                count = "---"
            else:
                emerged, diffused = (period(p) for p in dates[code])
                count = style.count(assigned.get(code, 0))
            # The era table's in_has_any_automation column is not shown: it repeats the class
            # headings. Check that it carries no other information.
            assert int(eras.loc[code, "in_has_any_automation"]) == (cls != "AI"), code
            lines.append(f"{tex(label)} & {tex(definition)} & {emerged} & {diffused} & {count} \\\\")
    body = "\n".join(lines)
    style.write_tabular("tab_codebook_families", body, [PROMPT, DATES, ERAS, TASKS],
                        "tab_codebook_families.py")


if __name__ == "__main__":
    main()
