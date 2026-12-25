SET timezone='UTC';
SET statement_timeout='16s';
SET jit=off;
-- History tables only. Timestamps are UTC instants. A schedule id + due is the occurrence key.
CREATE TABLE occ (
  sid uuid NOT NULL, due timestamptz NOT NULL, accepted timestamptz NOT NULL,
  ended timestamptz, outcome text, reason text, PRIMARY KEY (sid,due)
);
CREATE UNIQUE INDEX one_open ON occ(sid) WHERE outcome IS NULL;
CREATE TABLE attempt (
  sid uuid NOT NULL, due timestamptz NOT NULL, n int NOT NULL,
  decided timestamptz NOT NULL, launched timestamptz, ended timestamptz, elapsed_ms bigint,
  retry_at timestamptz, limit_ms int NOT NULL, exit_code int, cause text NOT NULL,
  state text NOT NULL, signal text, reason text, reached boolean, killed boolean,
  out_flag text, err_flag text, out_bytes bytea, err_bytes bytea,
  PRIMARY KEY (sid,due,n), FOREIGN KEY(sid,due) REFERENCES occ
);
CREATE INDEX recent_output ON attempt(sid,due,n) WHERE out_bytes IS NOT NULL;
CREATE TABLE gap (
  sid uuid NOT NULL, last_due timestamptz NOT NULL, first_due timestamptz NOT NULL,
  chosen timestamptz, blocked_by timestamptz, skipped bigint,
  rule text NOT NULL, circumstance text NOT NULL, PRIMARY KEY(sid,last_due)
);
CREATE INDEX awaiting_count ON gap(sid,last_due) WHERE skipped IS NULL;
