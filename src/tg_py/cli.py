import re
from xml.etree import ElementTree

import click

from tg_py.api import TelegramAPI


def _parse_choices(msg: str) -> tuple[str, list[str] | None]:
    match = re.search(r"<choices>.*?</choices>", msg, re.DOTALL)
    if not match:
        return msg, None
    question = msg[: match.start()].strip()
    try:
        root = ElementTree.fromstring(f"<r>{match.group()}</r>")
        choices = [ch.text.strip() for ch in root.findall(".//ch") if ch.text]
    except ElementTree.ParseError:
        return msg, None
    return question, choices or None


@click.command()
@click.argument("msg")
@click.option("--token", default="", envvar="TG_BOT_TOKEN")
@click.option("--chat_id", default="", envvar="TG_CHAT_ID")
@click.option(
    "--proxy",
    envvar="TG_PROXY",
    help="Set a proxy to use when doing HTTP requests to telegram API. Example: --proxy=socks5h://localhost:3128.",
)
@click.option("--strict/--no-strict", default=True, help="Only accept predefined choices (default: strict).")
def cli(msg, token, chat_id, proxy: str | None, strict: bool):
    api = TelegramAPI(token=token, chat_id=chat_id, proxy=proxy)
    question, choices = _parse_choices(msg)
    if choices:
        api.send_message_with_keyboard(question, choices)
        answer = api.poll_for_answer(choices=choices, strict=strict)
        click.echo(answer)
    else:
        api.send_message(msg)
