"""Identity, time, and approval correlation on normalized events only."""

from datetime import datetime


def seconds(a: str, b: str) -> float:
    return abs((datetime.fromisoformat(a.replace("Z", "+00:00")) -
                datetime.fromisoformat(b.replace("Z", "+00:00"))).total_seconds())


def approval_matches(transfer: dict, approval: dict, grace: int = 30) -> bool:
    if approval.get("kind") != "approval" or approval.get("approval_status") != "confirmed":
        return False
    fields = ("episode_id", "chain_execution_id", "chain_id", "token_contract",
              "transaction_hash", "treasury_address", "recipient", "amount")
    if any(str(transfer.get(field)).lower() != str(approval.get(field)).lower() for field in fields):
        return False
    # The approval may be ingested after the chain event, but must have been
    # recorded before or shortly after the transfer's block time.
    return seconds(transfer["event_time"], approval["event_time"]) <= grace


def linkable(secret: dict, transfer: dict, window: int = 600) -> bool:
    secret_time = datetime.fromisoformat(secret["event_time"].replace("Z", "+00:00"))
    transfer_time = datetime.fromisoformat(transfer["event_time"].replace("Z", "+00:00"))
    return (secret["episode_id"] == transfer["episode_id"] and
            secret["chain_execution_id"] == transfer["chain_execution_id"] and
            secret.get("treasury_address", "").lower() == transfer.get("treasury_address", "").lower() and
            secret.get("http_status") == 200 and
            secret.get("resource") == "secrets" and
            secret.get("namespace") == "wallet" and
            secret.get("name") == "treasury-key" and
            0 <= (transfer_time - secret_time).total_seconds() <= window)
