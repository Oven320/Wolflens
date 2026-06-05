# standard_v1 inference failure analysis

- eval rows: 6
- base rows: 3
- adapter rows: 3

## Counts
- adapter:faction_advice_too_similar: 2
- adapter:json_unparseable: 1
- adapter:missing_fields: 2
- adapter:repetitive_output: 1
- base:faction_advice_too_similar: 2
- base:json_unparseable: 1
- base:repetitive_output: 3
- base:selected_player_inconsistent: 1

## Conclusion
- Adapter is not recommended for reasoning.
- It may only be tested as a short structured style rewriter.
- Constrained decoding / schema repair is required before any UI use.
