"""Vérification indépendante des bases sur le dernier refus fictif."""
import subprocess
import time
import uuid

def sql(db, statement):
    args = ["docker", "compose", "--env-file", ".env", "--env-file", ".env.bank",
            "exec", "-T", "db", "psql", "-U", db, "-d", db, "-At", "-c", statement]
    return subprocess.check_output(args, text=True).strip()

event = uuid.UUID(sql("credit", """select payload::jsonb->>'eventId' from outbox
    where payload::jsonb->>'status'='REFUSED' and sent order by seq desc limit 1"""))
condition = f"payload::jsonb->>'eventId'='{event}'"

def copies(db):
    return int(sql(db, f"select count(*) from {db} where event_id='{event}'"))

assert copies("audit")==copies("notification")==1
assert sql("credit", f"update outbox set sent=false where {condition}")=="UPDATE 1"
for attempt in range(30):
    time.sleep(2)
    if sql("credit", f"select sent from outbox where {condition}")=="t":
        break
else:
    raise AssertionError("Publication non acquittée")
time.sleep(12)
assert copies("audit")==copies("notification")==1
print("Rejeu acquitté, un exemplaire par base.")