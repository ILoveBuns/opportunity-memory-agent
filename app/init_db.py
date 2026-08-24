from .repository import Repository


SCHEMA = """
CREATE TABLE IF NOT EXISTS opportunities (
    id UUID PRIMARY KEY,
    name STRING NOT NULL,
    reward_usd INT8 NOT NULL CHECK (reward_usd >= 0),
    deadline TIMESTAMPTZ NULL,
    confidence FLOAT8 NOT NULL CHECK (confidence BETWEEN 0 AND 1),
    status STRING NOT NULL CHECK (status IN ('candidate','active','blocked','submitted','closed')),
    next_action STRING NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS memory_events (
    id UUID PRIMARY KEY,
    opportunity_id UUID NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    kind STRING NOT NULL CHECK (kind IN ('created','review','progress','blocker','submission')),
    detail STRING NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    INDEX (opportunity_id, created_at)
);

CREATE TABLE IF NOT EXISTS executions (
    id UUID PRIMARY KEY,
    opportunity_id UUID NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    action_kind STRING NOT NULL CHECK (action_kind IN ('verify_evidence_sha256')),
    idempotency_key STRING NOT NULL,
    state STRING NOT NULL CHECK (state IN ('planned','approved','succeeded','failed')),
    input JSONB NOT NULL,
    result JSONB NULL,
    approval_note STRING NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    INDEX (opportunity_id, created_at)
);

ALTER TABLE executions ADD COLUMN IF NOT EXISTS idempotency_key STRING;
CREATE UNIQUE INDEX IF NOT EXISTS executions_idempotency_key
    ON executions (opportunity_id, action_kind, idempotency_key)
    WHERE idempotency_key IS NOT NULL;

CREATE TABLE IF NOT EXISTS notification_intents (
    id UUID PRIMARY KEY,
    opportunity_id UUID NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    channel STRING NOT NULL CHECK (channel IN ('email','webhook','in_app')),
    deduplication_key STRING NOT NULL,
    content_digest STRING NOT NULL,
    content_bytes INT8 NOT NULL CHECK (content_bytes > 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (opportunity_id, channel, deduplication_key)
);
"""


def main():
    repository = Repository()
    with repository.connection() as connection:
        connection.execute(SCHEMA)
        connection.commit()


if __name__ == "__main__":
    main()
