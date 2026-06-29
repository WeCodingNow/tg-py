import click

from tg_py.api import TelegramAPI


@click.command()
@click.argument("msg")
@click.option("--token", default="", envvar="TG_BOT_TOKEN")
@click.option("--chat_id", default="", envvar="TG_CHAT_ID")
@click.option(
    "--proxy",
    envvar="TG_PROXY",
    help="Set a proxy to use when doing HTTP requests to telegram API. Example: --proxy=socks5h://localhost:3128.",
)
def cli(msg, token, chat_id, proxy: str | None):
    api = TelegramAPI(token=token, chat_id=chat_id, proxy=proxy)
    api.send_message(msg)
