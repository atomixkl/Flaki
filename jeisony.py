import json
import time
from pathlib import Path

DATA_DIR = Path("data")

WARNSF = "warns.json"
MAX_WARNS = 3

def load_json(filename: str, default: dict | list | None = None):
    fallback = {} if default is None else default
    path = DATA_DIR / filename

    if not path.exists():
        return fallback

    with path.open("r", encoding="utf-8") as f:
        return json.load(f)

def save_json(filename: str, data) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / filename

    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

warns_data: dict = load_json(WARNSF, {})

def get_user_warns(guild_id: int, user_id: int) -> list[dict]:
    return warns_data.get(str(guild_id), {}).get(str(user_id), [])

def add_warn(guild_id: int, user_id: int, reason: str, moderator_id: int, user_name: str | None = None, moderator_name: str | None = None) -> int:
    gid = str(guild_id)
    uid = str(user_id)

    guild_warns = warns_data.setdefault(gid, {})
    user_warns = guild_warns.setdefault(uid, [])

    entry: dict = {
        "reason": reason,
        "moderator_id": moderator_id,
    }

    if user_name:
        entry["user_name"] = user_name
    if moderator_name:
        entry["moderator_name"] = moderator_name

    user_warns.append(entry)
    
    save_json(WARNSF, warns_data)
    return len(user_warns)

def clear_warns(guild_id: int, user_id: int) -> None:
    gid = str(guild_id)
    uid = str(user_id)

    if gid in warns_data and uid in warns_data[gid]:
        del warns_data[gid][uid]
        save_json(WARNSF, warns_data)

def get_guild_warns(guild_id: int) -> dict[str, list[dict]]:
    guild_data = warns_data.get(str(guild_id), {})
    return {uid: entries for uid, entries in guild_data.items() if entries}


# ------------------------------------------------------------------------------


BANSF= "bans.json"
bans_data = load_json(BANSF, {})

def add_tempban(guild_id: int, user_id: int, expires_at: float, reason: str, moderator_id: int,
    user_name: str | None = None, moderator_name: str | None = None) -> None:

    gid = str(guild_id)
    uid = str(user_id)

    guild_bans = bans_data.setdefault(gid, {})
    entry: dict = {"expires_at": expires_at, "reason": reason, "moderator_id": moderator_id}
    if user_name:
        entry["user_name"] = user_name
    if moderator_name:
        entry["moderator_name"] = moderator_name

    guild_bans[uid] = entry
    save_json(BANSF, bans_data)

def remove_tempban(guild_id: int, user_id: int) -> bool:
    gid = str(guild_id)
    uid = str(user_id)

    if gid in bans_data and uid in bans_data[gid]:
        del bans_data[gid][uid]
        if not bans_data[gid]:
            del bans_data[gid]
        save_json(BANSF, bans_data)
        return True
    return False


def get_due_tempbans(now_ts: float) -> list[tuple[int, int, dict]]:
    due: list[tuple[int, int, dict]] = []
    for gid, guild_bans in list(bans_data.items()):
        for uid, info in list(guild_bans.items()):
            if float(info.get("expires_at", 0)) <= now_ts:
                due.append((int(gid), int(uid), info))
    return due

def get_guild_tempbans(guild_id: int, now_ts: float | None = None) -> dict[str, dict]:
    gid = str(guild_id)
    guild_bans = bans_data.get(gid)
    if not isinstance(guild_bans, dict):
        return {}

    now = time.time() if now_ts is None else now_ts
    active: dict[str, dict] = {}
    for uid, info in guild_bans.items():
        if not isinstance(info, dict):
            continue
        if float(info.get("expires_at", 0)) > now:
            active[uid] = info
    return active