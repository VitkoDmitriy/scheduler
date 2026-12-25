# Recording format additions (`q08-final4`)

The existing recording format from `q08-final` stays valid and backward-compatible.
Two optional request-send/receive fields were added to the observer output, and one optional per-record message table is accepted by the evaluator:

1. **`hold_samples` entries (optional 4th element):**
   - Existing form (still accepted): `[t_recv_s, schedule_name, waiting_dict]`
   - Extended form emitted by the observer: `[t_recv_s, schedule_name, waiting_dict, t_send_s]`
   - `t_send_s` and `t_recv_s` are seconds relative to `anchor` (rounded to 3 decimals) when the HTTP status request was sent and its response received (`0 <= t_send_s <= t_recv_s`).
   - When `t_send_s` is omitted, the request interval is treated as `[max(0.0, t_recv_s - poll_timeout_s), t_recv_s]` (`poll_timeout_s = 0.4` s).

2. **`at_cutoff[schedule_name]` (optional `t_send` and `t_recv` keys):**
   - Existing form (still accepted): `{"awaiting": [due_ms, ...]}`
   - Extended form emitted by the observer: `{"awaiting": [due_ms, ...], "t_send": t_send_s, "t_recv": t_recv_s}`
   - `t_send` and `t_recv` are seconds relative to `anchor` when the cutoff status request was sent and received (`t_send <= t_recv`).
   - When omitted, the lower bound of the cutoff read defaults to `kill_window_s`.

3. **`history_read` (optional top-level dict on a record):**
   - Optional map `{schedule_name: [t_send_s, t_recv_s]}` recording when the final post-restart history `H[schedule_name]` (including `H[schedule_name].waiting`) was fetched (`t_send_s <= t_recv_s`, seconds relative to `anchor`).
   - When omitted, the final `H[schedule_name].waiting` snapshot is evaluated at `max(window_end, first_post_window_kill)` (or `window_end` if no post-window kill is recorded).

4. **`status_messages` (optional top-level dict on a record):**
   - Optional map `{exact_message_string: "observed_fact" | "cause_unknown" | "claims_cause"}` merged over the default reviewed table in `status_messages.json`.
   - Any non-empty `waiting.because` message not present in the merged table produces `INCONCLUSIVE`.
