# Full Game Records

`data/games_full/` stores full-length `GameRecord` files from night zero through
`game_end`.

Each record must include speech-order metadata, complete day speeches for alive
players, full votes, public deaths, last words, hidden truth, and final result.
Run `python tools/verify_full_game_records.py` before using these records for UI
or evaluation work.
