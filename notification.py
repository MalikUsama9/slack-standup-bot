import logging
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from slack_sdk.http_retry.builtin_handlers import RateLimitErrorRetryHandler

client = None


def init_client(token):
    global client
    client = WebClient(token=token)
    client.retry_handlers.append(RateLimitErrorRetryHandler(max_retry_count=3))
    return client


def get_channel_members(channel_id, only_ids=None):
    """Return {user_id: {"name"}} for the real, active people in the channel."""
    member_ids = []
    for page in client.conversations_members(channel=channel_id, limit=200):
        member_ids.extend(page["members"])
    people = {}
    for uid in member_ids:
        if uid == "USLACKBOT":
            continue
        if only_ids and uid not in only_ids:
            continue
        try:
            user = client.users_info(user=uid)["user"]
        except SlackApiError as e:
            logging.error("Cannot read user %s: %s", uid, e.response["error"])
            continue
        if user.get("is_bot") or user.get("deleted"):
            continue
        people[uid] = {"name": user["name"]}
    return people


def open_dm(user_id):
    """Return the channel id of the private chat with this person."""
    return client.conversations_open(users=user_id)["channel"]["id"]


def send(channel, text, thread_ts=None):
    """Send a message and return its timestamp."""
    kwargs = {"channel": channel, "text": text}
    if thread_ts:
        kwargs["thread_ts"] = thread_ts
    return client.chat_postMessage(**kwargs)["ts"]