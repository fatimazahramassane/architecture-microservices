create table if not exists credit(
 id uuid primary key, reference text unique not null, customer_id text not null,
 amount numeric(15,2) not null check(amount>0), duration_months integer not null check(duration_months>0),
 status text not null default 'PENDING', channel text not null, reason text,
 created_at timestamptz not null default clock_timestamp(), decided_at timestamptz, decided_by text,
 request_id uuid not null, unique(customer_id,request_id)
);
create table if not exists binding(
 customer_id text primary key, telegram text unique, code uuid unique, expires timestamptz,
 binding_id uuid unique
);
create table if not exists outbox(
 seq bigserial primary key, reference text not null, payload text not null, sent boolean default false
);