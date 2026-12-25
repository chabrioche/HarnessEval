# Write the card

1. `inputs/card.toml` holds what only the author knows, and comes filled in for the example. When the
   harness is another one, replace all of it. Ask the user for the owner and the license: never
   guess them.
2. If a finished campaign already tested this version of the harness, use `./hwb card --from`, which is
   free. Otherwise `./hwb card` runs the scenarios: agree on the cost first.
3. If the campaign stops after its first runs, continue it with `./hwb run --continue`, then use
   `./hwb card --from`.
4. The card has a column "Without harness" when a baseline matches. It is optional: propose it with its
   cost, then use `./hwb card --from` again.
