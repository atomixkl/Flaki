import json
import time
import discord
import uuid
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

DATA_DIR = Path("data")

WARNSF = "warns.json"

BANSF = "bans.json"

GUILDS_CONF_F = "guildscf.json"

DEFAULT_TIMEZONE = "Europe/Kyiv"


def load_json(filename: str, default: dict | list | None = None):
    fallback = {} if default is None else default
    path = DATA_DIR / filename

    if not path.exists():
        return fallback

    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return fallback

    if isinstance(fallback, dict) and not isinstance(data, dict):
        return fallback
    if isinstance(fallback, list) and not isinstance(data, list):
        return fallback

    return data


def save_json(filename: str, data) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / filename

    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ------------------------------------------------------------------------------


warns_data: dict = load_json(WARNSF, {})


def get_user_warns(guild_id: int, user_id: int) -> list[dict]:
    guild_warns = warns_data.get(str(guild_id), {})
    if not isinstance(guild_warns, dict):
        return []
    user_warns = guild_warns.get(str(user_id), [])
    return user_warns if isinstance(user_warns, list) else []


def add_warn(
    guild_id: int,
    user_id: int,
    reason: str,
    moderator_id: int,
    user_name: str | None = None,
    moderator_name: str | None = None,
) -> int:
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
        if not warns_data[gid]:
            del warns_data[gid]
        save_json(WARNSF, warns_data)


def get_guild_warns(guild_id: int) -> dict[str, list[dict]]:
    guild_data = warns_data.get(str(guild_id), {})
    if not isinstance(guild_data, dict):
        return {}
    return {uid: entries for uid, entries in guild_data.items() if entries}


# ------------------------------------------------------------------------------


bans_data: dict = load_json(BANSF, {})


def add_tempban(
    guild_id: int,
    user_id: int,
    expires_at: float,
    reason: str,
    moderator_id: int,
    user_name: str | None = None,
    moderator_name: str | None = None,
) -> None:
    gid = str(guild_id)
    uid = str(user_id)

    guild_bans = bans_data.setdefault(gid, {})
    entry: dict = {
        "expires_at": expires_at,
        "reason": reason,
        "moderator_id": moderator_id,
    }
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
        if not isinstance(guild_bans, dict):
            continue
        for uid, info in list(guild_bans.items()):
            if isinstance(info, dict) and float(info.get("expires_at", 0)) <= now_ts:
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


# ------------------------------------------------------------------------------


guilds_data: dict = load_json(GUILDS_CONF_F, {})


def ensure_guild_cfg(guild_id: int) -> dict:
    gid = str(guild_id)
    cfg = guilds_data.get(gid)
    if not isinstance(cfg, dict):
        cfg = {}
        guilds_data[gid] = cfg
    return cfg


def get_guild_config(guild_id: int) -> dict:
    cfg = guilds_data.get(str(guild_id), {})
    return cfg if isinstance(cfg, dict) else {}

# ------------------------------------------------------------------------------


def set_report_channel(guild_id: int, channel_id: int | None) -> None:
    cfg = ensure_guild_cfg(guild_id)
    if channel_id is None:
        cfg.pop("report_channel_id", None)
    else:
        cfg["report_channel_id"] = channel_id
    save_json(GUILDS_CONF_F, guilds_data)


def get_report_channel(guild_id: int) -> int | None:
    val = get_guild_config(guild_id).get("report_channel_id")
    return int(val) if isinstance(val, int) else None

# ------------------------------------------------------------------------------


def is_valid_timezone(tz_name: str) -> bool:
    cleaned = tz_name.strip()
    if not cleaned:
        return False
    try:
        ZoneInfo(cleaned)
        return True
    except (ZoneInfoNotFoundError, ValueError):
        return False


def set_guild_timezone(guild_id: int, timezone: str) -> None:
    cleaned = timezone.strip()
    if not is_valid_timezone(cleaned):
        raise ValueError(f"Некоректний часовий пояс: {timezone}")

    cfg = ensure_guild_cfg(guild_id)
    cfg["timezone"] = cleaned
    save_json(GUILDS_CONF_F, guilds_data)


def get_guild_timezone(guild_id: int) -> str:
    tz = get_guild_config(guild_id).get("timezone")
    if isinstance(tz, str):
        cleaned = tz.strip()
        if cleaned and is_valid_timezone(cleaned):
            return cleaned
    return DEFAULT_TIMEZONE

# ------------------------------------------------------------------------------


def set_guild_log_channel_id(guild_id: int, channel_id: int | None) -> None:
    cfg = ensure_guild_cfg(guild_id)
    if channel_id is None:
        cfg.pop("log_channel_id", None)
    else:
        cfg["log_channel_id"] = channel_id
    save_json(GUILDS_CONF_F, guilds_data)

def get_guild_log_channel_id(guild_id: int) -> int | None:
    val = get_guild_config(guild_id).get("log_channel_id")
    return int(val) if not isinstance(val, bool) and isinstance(val, int) else None

def лоґ_канал(guild: discord.Guild | None) -> discord.TextChannel | None:
    if guild is None:
        return None

    log_channel_id = get_guild_log_channel_id(guild.id)
    if not log_channel_id:
        return None

    channel = guild.get_channel(log_channel_id)
    return channel if isinstance(channel, discord.TextChannel) else None

# ------------------------------------------------------------------------------


def set_greetings_channel(guild_id: int, channel_id: int | None) -> None:
    cfg = ensure_guild_cfg(guild_id)
    if channel_id is None:
        cfg.pop("greetings_channel_id", None)
    else:
        cfg["greetings_channel_id"] = channel_id
    save_json(GUILDS_CONF_F, guilds_data)


def канал_привітань(guild: discord.Guild | None) -> discord.TextChannel | None:
    if guild is None:
        return None

    val = get_guild_config(guild.id).get("greetings_channel_id")
    channel_id = int(val) if not isinstance(val, bool) and isinstance(val, int) else None
    if not channel_id:
        return None

    channel = guild.get_channel(channel_id)
    return channel if isinstance(channel, discord.TextChannel) else None

# ------------------------------------------------------------------------------

def set_birthdays_channel(guild_id: int, channel_id: int | None) -> None:
    cfg = ensure_guild_cfg(guild_id)
    if channel_id is None:
        cfg.pop("birthdays_channel_id", None)
    else:
        cfg["birthdays_channel_id"] = channel_id
    save_json(GUILDS_CONF_F, guilds_data)


def канал_днів_народження(guild: discord.Guild | None) -> discord.TextChannel | None:
    if guild is None:
        return None

    val = get_guild_config(guild.id).get("birthdays_channel_id")
    channel_id = val if isinstance(val, int) and not isinstance(val, bool) else None
    if not channel_id:
        return None

    channel = guild.get_channel(channel_id)
    return channel if isinstance(channel, discord.TextChannel) else None

BIRTHDAYS_F = "birthdays.json"
birthdays_data: dict = load_json(BIRTHDAYS_F, {})


def bday_guild(guild_id: int) -> dict:
    guilds = birthdays_data.setdefault("guilds", {})
    if not isinstance(guilds, dict):
        guilds = {}
        birthdays_data["guilds"] = guilds

    gid = str(guild_id)
    g = guilds.get(gid)
    if not isinstance(g, dict):
        g = {}
        guilds[gid] = g
    return g


def set_user_birthday(guild_id: int, user_id: int, день: int, місяць: int, last_active: int | None = None) -> None:

    g = bday_guild(guild_id)
    uid = str(user_id)
    old_entry = g.get(uid)
    old_active = old_entry.get("last_active") if isinstance(old_entry, dict) else None

    g[uid] = {
        "day": день,
        "month": місяць,
        "last_active": last_active if last_active is not None else old_active}
    save_json(BIRTHDAYS_F, birthdays_data)


def remove_user_birthday(guild_id: int, user_id: int) -> bool:
    g = bday_guild(guild_id)
    uid = str(user_id)
    if uid in g:
        del g[uid]
        save_json(BIRTHDAYS_F, birthdays_data)
        return True
    return False


def get_guild_birthdays(guild_id: int) -> dict[str, dict]:
    g = bday_guild(guild_id)
    return {uid: info for uid, info in g.items() if isinstance(info, dict)}


def update_user_activity(guild_id: int, user_id: int, ts: int, min_interval: int = 86400) -> None:
    g = bday_guild(guild_id)
    uid = str(user_id)
    entry = g.get(uid)
    if not isinstance(entry, dict):
        return

    old_ts = entry.get("last_active")
    if isinstance(old_ts, (int, float)) and not isinstance(old_ts, bool):
        if ts - old_ts < min_interval:
            return

    entry["last_active"] = ts
    save_json(BIRTHDAYS_F, birthdays_data)

def set_last_birthday_greeted(guild_id: int, date_str: str) -> None:
    greeted = birthdays_data.setdefault("last_greeted", {})
    if not isinstance(greeted, dict):
        greeted = {}
        birthdays_data["last_greeted"] = greeted
    greeted[str(guild_id)] = date_str
    save_json(BIRTHDAYS_F, birthdays_data)


def get_last_birthday_greeted(guild_id: int) -> str | None:
    greeted = birthdays_data.get("last_greeted")
    if not isinstance(greeted, dict):
        return None
    val = greeted.get(str(guild_id))
    return val if isinstance(val, str) else None

# ------------------------------------------------------------------------------


REMINDERS_F = "reminders.json"
reminders_data: list = load_json(REMINDERS_F, [])
if not isinstance(reminders_data, list):
    reminders_data = []

def add_reminder(user_id: int, channel_id: int, due_at: float, text: str, guild_id: int | None = None) -> dict:
    entry = {
        "id": uuid.uuid4().hex[:8],
        "guild_id": guild_id,
        "channel_id": int(channel_id),
        "user_id": int(user_id),
        "due_at": float(due_at),
        "text": text.strip(),
        "created_at": time.time(),
    }
    reminders_data.append(entry)
    save_json(REMINDERS_F, reminders_data)
    return entry

def get_due_reminders(now_ts: float | None = None) -> list[dict]:
    now = time.time() if now_ts is None else float(now_ts)
    due: list[dict] = []
    for item in reminders_data:
        if isinstance(item, dict) and float(item.get("due_at", 0)) <= now:
            due.append(item)
    return due

def remove_reminder(reminder_id: str) -> bool:
    for i, item in enumerate(reminders_data):
        if isinstance(item, dict) and item.get("id") == reminder_id:
            del reminders_data[i]
            save_json(REMINDERS_F, reminders_data)
            return True
    return False

def get_user_reminders(user_id: int, guild_id: int | None = None) -> list[dict]:
    uid = int(user_id)
    result: list[dict] = []
    for item in reminders_data:
        if not isinstance(item, dict) or item.get("user_id") != uid:
            continue
        if guild_id is not None and item.get("guild_id") != guild_id:
            continue
        result.append(item)
    return sorted(result, key=lambda x: float(x.get("due_at", 0)))

def set_reminders_channel(guild_id: int, channel_id: int | None) -> None:
    cfg = ensure_guild_cfg(guild_id)
    if channel_id is None:
        cfg.pop("reminders_channel_id", None)
    else:
        cfg["reminders_channel_id"] = channel_id
    save_json(GUILDS_CONF_F, guilds_data)

def get_reminders_channel_id(guild_id: int) -> int | None:
    val = get_guild_config(guild_id).get("reminders_channel_id")
    return val if isinstance(val, int) and not isinstance(val, bool) else None