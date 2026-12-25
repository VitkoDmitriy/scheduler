# Growing waits after repeated crashes, and a known way to starve

A command that brings the service down is repeated without a limit, so it can do that again and again and interrupt everyone else. After repeated interruptions, a schedule therefore waits longer and longer, and such schedules take turns, except when one has waited for its longest time, after a resume, or for a planned retry. This keeps all state with the schedule itself and met every limit that was set before measuring. The price is that a healthy command can still be interrupted forever while the crashes go on, in proven cases even next to a single crashing schedule. An operator then has to pause the likely ones.

## Considered options

- **No protection:** a healthy command of 2 seconds finished only after the crashes stopped.
- **All interrupted schedules wait together and take turns (AR):** breaks all known cycles on paper, but was never built, may miss a limit with few places, and needs decisions over all schedules at once.
- **Tell apart a schedule that crashed the service alone (R3e):** still starves next to a single culprit, and holds culprits back longer than allowed.
- **Isolate each command in its own container or control group:** needs rights that the service doesn't have on purpose.

## Consequences

- A new attempt after a crash can wait, and schedules are no longer fully independent of each other.
- A waiting schedule is only a suspect. The service never names a cause and never pauses or gives up a schedule by itself.
- Once the crashes stop, everything owed runs without help.
