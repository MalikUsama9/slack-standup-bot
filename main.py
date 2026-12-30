import argparse
import logging
import time
from datetime import datetime, timedelta

import pytz

import monday_board as board
import notification as notif
import response_handler as resp
from config import QUESTIONS, get_config

TIMEZONE = pytz.timezone("Asia/Karachi")
RUN_HOUR, RUN_MINUTE = 18, 32
POLL_SECONDS = 20

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("bot.log", encoding="utf-8")],
)


def wait_until_run_time():
    now = datetime.now(TIMEZONE)
    target = now.replace(hour=RUN_HOUR, minute=RUN_MINUTE, second=0, microsecond=0)
    if target <= now:
        target += timedelta(days=1)
    logging.info("Waiting until %s (Pakistan time)", target.strftime("%Y-%m-%d %H:%M"))
    while datetime.now(TIMEZONE) < target:
        time.sleep(20)


def missing_numbers(person):
    return [str(i + 1) for i in range(len(QUESTIONS)) if i not in person["answers"]]


def check_replies(uid, person, channel, question_ts):
    for i, ts in enumerate(question_ts):
        if i in person["answers"]:
            continue
        text = resp.get_thread_reply(channel, ts, uid)
        if text:
            person["answers"][i] = text


def save_report(person, config, column_id, today):
    group_name = f"Group for {today} - {person['name']}"
    group_id = board.get_or_create_group(config["monday_api_key"], config["board_id"], group_name)
    for i, question in enumerate(QUESTIONS):
        board.save_answer(config["monday_api_key"], config["board_id"], group_id,
                          column_id, question, person["answers"][i])


def run(config):
    notif.init_client(config["slack_token"])
    column_id = board.answer_column_id(config["monday_api_key"], config["board_id"])
    channel = config["group_channel_id"]
    people = notif.get_channel_members(channel, config["test_user_ids"])
    if not people:
        raise SystemExit("No people found in the channel. Check GROUP_CHANNEL_ID "
                         "and that the bot was invited to the channel.")
    today = datetime.now(TIMEZONE).strftime("%Y-%m-%d")

    notif.send(channel, f"Daily standup for {today}. Please reply *in the thread* "
                        "under each question below.")
    question_ts = [notif.send(channel, f"*Question {i + 1}:* {q}")
                   for i, q in enumerate(QUESTIONS)]
    start = time.time()

    for person in people.values():
        person.update(answers={}, status="waiting")
    group_reminded = dm_reminded = False

    while any(p["status"] == "waiting" for p in people.values()):
        time.sleep(POLL_SECONDS)
        elapsed = time.time() - start

        for uid, person in people.items():
            if person["status"] != "waiting":
                continue
            try:
                check_replies(uid, person, channel, question_ts)
                if len(person["answers"]) == len(QUESTIONS):
                    save_report(person, config, column_id, today)
                    person["status"] = "done"
                    logging.info("Saved report from %s", person["name"])
                    notif.send(channel, f"Thank you <@{uid}>, your report is saved.",
                               thread_ts=question_ts[0])
            except Exception:
                logging.exception("Problem with %s, will retry", person["name"])

        waiting = {u: p for u, p in people.items() if p["status"] == "waiting"}
        if not waiting:
            break

        if not group_reminded and elapsed >= config["group_reminder_seconds"]:
            names = " ".join(f"<@{u}>" for u in waiting)
            notif.send(channel, f"Reminder: {names} have not sent today's report yet. "
                                "Please reply in the threads above.")
            group_reminded = True
            logging.info("Group reminder sent")

        if not dm_reminded and elapsed >= config["dm_reminder_seconds"]:
            for uid, person in waiting.items():
                try:
                    notif.send(notif.open_dm(uid),
                               "Reminder: you have not sent today's standup report. "
                               f"Please answer question(s) {', '.join(missing_numbers(person))} "
                               "in the threads in the standup channel.")
                except Exception:
                    logging.exception("Could not send private reminder to %s", person["name"])
            dm_reminded = True
            logging.info("Private reminders sent")

        if elapsed >= config["admin_alert_seconds"]:
            admin_dm = notif.open_dm(config["admin_user_id"])
            for uid, person in waiting.items():
                notif.send(admin_dm, f"{person['name']} did not send today's report "
                                     f"({today}). Nothing was saved for them.")
                person["status"] = "missed"
                logging.info("No report from %s", person["name"])

    done = sum(1 for p in people.values() if p["status"] == "done")
    try:
        notif.send(notif.open_dm(config["admin_user_id"]),
                   f"Standup finished: {done} of {len(people)} reports saved.")
    except Exception:
        logging.exception("Could not send summary to admin")
    logging.info("Standup finished")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--now", action="store_true", help="run immediately")
    args = parser.parse_args()
    settings = get_config()
    if not args.now:
        wait_until_run_time()
    run(settings)