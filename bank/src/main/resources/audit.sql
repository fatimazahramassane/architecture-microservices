create table if not exists audit(
 id bigserial primary key, event_id uuid unique not null, reference text not null,
 customer_id text not null, payload jsonb not null
);