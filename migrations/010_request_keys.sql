-- Requests that a client may repeat, with the answer that they got. Kept for good.
create table request_keys (
  -- The same key for another kind of request is another key.
  kind text not null check (kind in ('create_schedule', 'import')),
  key text not null check (length(key) between 1 and 255),
  -- SHA-256 of the body, byte for byte.
  fingerprint bytea not null check (length(fingerprint) = 32),
  -- The answer as it was sent. Only null inside of the transaction that claims the key.
  status smallint,
  body text,
  primary key (kind, key)
);
