# Tiny Checkers Engine

A checkers engine (8x8 English draughts) in under 4 KB of Python.
It plays through the make.fun env: iterative-deepening alpha-beta search
with a fixed node budget (never a clock), quiescence on captures,
material and advancement evaluation. Deterministic for replay.
