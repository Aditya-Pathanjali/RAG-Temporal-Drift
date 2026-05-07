from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Claim:
    entity: str
    relation: str
    value: str

    @property
    def text(self) -> str:
        return f"({self.entity}, {self.relation}, {self.value})"


def extract_claim(row: dict[str, str], baseline_output: dict[str, str]) -> Claim:
    return Claim(
        entity=row["entity"],
        relation=row["relation"],
        value=baseline_output["baseline_answer"],
    )
