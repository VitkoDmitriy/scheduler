These calculations contain mistakes and support nothing. They stay because the log refers to them.

- `c-floor.py`, `c-floor2.py`: all restarts of a run take almost the same time.
- `c-floor3.py`: a schedule accepts its next due time before its last result is saved, against Q03-R2.

`architect-review` found both. The corrected calculation is [../c-floor.py](../c-floor.py).
