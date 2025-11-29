
import os
import random
from datetime import datetime, timedelta

# ===============================
# CloudWatch Log Generator Script
# ===============================

SERVICES = [
    "AuthService", "OrderService", "PaymentService",
    "DBService", "SearchService", "NotificationService"
]

LEVELS = ["INFO", "WARNING", "ERROR", "CRITICAL", "DEBUG"]

ERROR_CODES = ["E100", "E201", "DB_CONN", "TIMEOUT", "AUTH_FAIL", "PAYMENT_502", "INDEX_ERR"]

MESSAGES = {
    "AuthService": [
        "User login succeeded user_id={uid}",
        "User login failed for user_id={uid} reason=invalid_credentials code={code}",
        "Token refreshed for user_id={uid}",
        "Password reset request received user_id={uid}"
    ],
    "OrderService": [
        "Order processed order_id={oid} amount={amt:.2f}",
        "Order failed order_id={oid} reason=out_of_stock code={code}",
        "Order queued order_id={oid} priority={prio}"
    ],
    "PaymentService": [
        "Payment processed order_id={oid} txn_id={tx} time_ms={t}",
        "Payment retry attempt={attempt} order_id={oid} reason={reason}",
        "Payment gateway timeout order_id={oid} code={code}"
    ],
    "DBService": [
        "Database query executed duration_ms={t} rows={r}",
        "Database timeout on connection pool duration_ms={t} code={code}",
        "DB connection established pool_size={p}"
    ],
    "SearchService": [
        "Search completed query=\"{q}\" results={r} time_ms={t}",
        "Search index rebuild started batch={b}",
        "Search index error shard={s} code={code}"
    ],
    "NotificationService": [
        "Email sent to user_id={uid} template={tpl}",
        "Notification failed user_id={uid} channel={ch} reason={reason} code={code}",
        "Push sent user_id={uid} device_type={dt}"
    ]
}

def random_timestamp(start: datetime, end: datetime) -> str:
    """Creates a random timestamp between two datetimes."""
    delta = end - start
    rand_seconds = random.randint(0, int(delta.total_seconds()))
    ts = start + timedelta(seconds=rand_seconds)
    return ts.strftime("%Y-%m-%dT%H:%M:%SZ")


def generate_log_line(now_start, now_end):
    """Generates one log entry."""
    service = random.choice(SERVICES)
    level = random.choices(LEVELS, weights=[60, 20, 12, 2, 6])[0]
    tpl = random.choice(MESSAGES[service])

    context = {
        "uid": random.randint(100, 9999),
        "oid": random.randint(10000, 999999),
        "amt": random.uniform(10, 1500),
        "t": random.randint(5, 3000),
        "r": random.randint(0, 500),
        "prio": random.choice(["low", "medium", "high"]),
        "tx": f"TX{random.randint(100000, 999999)}",
        "code": random.choice(ERROR_CODES) if random.random() < 0.15 else "NONE",
        "reason": random.choice(["network_error", "invalid_payload", "rate_limit", "auth_failure"]),
        "q": random.choice(["laptop", "smartphone", "headphones", "coffee maker", "wireless mouse"]),
        "b": random.randint(1, 100),
        "s": random.randint(0, 10),
        "tpl": random.choice(["welcome", "invoice", "promotion"]),
        "ch": random.choice(["email", "sms", "push"]),
        "dt": random.choice(["android", "ios", "web"]),
        "p": random.randint(1, 50),
        "attempt": random.randint(1, 5)
    }

    message = tpl.format_map(context)

    meta = f"response_time_ms={context['t']}"
    if context["code"] != "NONE":
        meta += f" error_code={context['code']}"

    timestamp = random_timestamp(now_start, now_end)
    return f"{timestamp} {level} [{service}] {message} {meta}"


def generate_cloudwatch_logs(
    output_path: str,
    num_logs: int = 50000,
    days_range: int = 7
):
    """Generates synthetic CloudWatch-like logs."""
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(days=days_range)

    folder = os.path.dirname(output_path)
    print("folder",folder)
    if folder:
        os.makedirs(folder, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        for i in range(num_logs):
            f.write(generate_log_line(start_time, end_time) + "\n")
            if (i + 1) % 10000 == 0:
                print(f"Generated {i+1} lines...")

    print(f"\nDone! Generated {num_logs} logs at: {output_path}")


if __name__ == "__main__":
    OUTPUT = "cloudwatch_sample.log"
    NUM = 50000  # Change as needed
    generate_cloudwatch_logs(OUTPUT, NUM)
    print(f"Sample log file ready: {OUTPUT}")
