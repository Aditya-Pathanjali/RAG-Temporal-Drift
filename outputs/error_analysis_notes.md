# Error Analysis Notes

## Unexpected finding 1: Temporal intent is often implicit

Many questions do not contain words such as `current` or `today`, but still ask for a current fact. For example, `Who is the Prime Minister of the United Kingdom?` is temporally sensitive because the relation `head_of_government` changes over time. This supports including relation type as a feature, not only temporal keywords.

## Unexpected finding 2: Some relations need special verification logic

The Twitter/X leadership example is difficult to verify as a single clean current fact because public company leadership changed after the 2022 snapshot and reporting after Linda Yaccarino's resignation does not map neatly onto one direct property. This motivates relation-specific SPARQL templates and manual verification notes for ambiguous organisations.

## Pilot outcome

The expanded pilot is still intentionally controlled, so the detector is expected to classify all rows correctly. The value of this stage is feasibility: it proves that claims, verification results, scores, Weka features, and evaluation metrics can be produced end-to-end before scaling to TimeQA.
