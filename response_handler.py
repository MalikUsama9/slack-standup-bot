import notification as notif


def get_thread_reply(channel, parent_ts, user_id):
    """Return what this person wrote in the thread under a message, or None."""
    result = notif.client.conversations_replies(channel=channel, ts=parent_ts, limit=200)
    mine = [m for m in result["messages"]
            if m.get("user") == user_id and m.get("text") and m["ts"] != parent_ts]
    if not mine:
        return None
    mine.sort(key=lambda m: float(m["ts"]))
    return "\n".join(m["text"] for m in mine)