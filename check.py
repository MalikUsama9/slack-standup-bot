import notification as notif
from config import get_config

c = get_config()
notif.init_client(c["slack_token"])
uid = c["test_user_ids"][0]
channel = notif.client.conversations_open(users=uid)["channel"]["id"]

print("ID in .env:", uid)
for m in notif.client.conversations_history(channel=channel, limit=5)["messages"]:
    print(m.get("user"), "|", m.get("text", "")[:40], "| MATCH" if m.get("user") == uid else "")
