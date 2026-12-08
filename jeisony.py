import json
import time
import discord
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

DATA_DIR = Path("data")

WARNSF = "warns.json"
DEFAULT_MAX_WARNS = 3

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


def set_guild_max_warns(guild_id: int, max_warns: int) -> None:
    if isinstance(max_warns, bool) or not isinstance(max_warns, int) or max_warns < 1:
        raise ValueError("Максимальна кількіть варнів має бути додатним цілим числом")

    cfg = ensure_guild_cfg(guild_id)
    cfg["max_warns"] = max_warns
    save_json(GUILDS_CONF_F, guilds_data)


def get_guild_max_warns(guild_id: int) -> int:
    val = get_guild_config(guild_id).get("max_warns")
    if not isinstance(val, bool) and isinstance(val, int) and val >= 1:
        return val
    return DEFAULT_MAX_WARNS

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

# ------------------------------------------------------------------------------s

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

    channel_id = get_greetings_channel_id(guild.id)
    if not channel_id:
        return None

    channel = guild.get_channel(channel_id)
    return channel if isinstance(channel, discord.TextChannel) else None

# ------------------------------------------------------------------------------s


def set_birthday_channel(guild_id: int, channel_id: int | None) -> None:
    cfg = ensure_guild_cfg(guild_id)
    if channel_id is None:
        cfg.pop("birthday_channel_id", None)
    else:
        cfg["birthday_channel_id"] = channel_id
    save_json(GUILDS_CONF_F, guilds_data)


def канал_днів_народження(guild: discord.Guild | None) -> discord.TextChannel | None:
    if guild is None:
        return None

    val = get_guild_config(guild.id).get("birthday_channel_id")
    channel_id = int(val) if not isinstance(val, bool) and isinstance(val, int) else None
    if not channel_id:
        return None

    channel = guild.get_channel(channel_id)
    return channel if isinstance(channel, discord.TextChannel) else None