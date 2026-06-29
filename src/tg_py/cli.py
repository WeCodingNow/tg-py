import click

from tg_py.api import TelegramAPI


@click.command()
@click.argument("msg")
@click.option("--token", default="", envvar="TG_BOT_TOKEN")
@click.option("--chat_id", default="", envvar="TG_CHAT_ID")
def cli(msg, token, chat_id):
    api = TelegramAPI(token=token, chat_id=chat_id)
    api.send_message(msg)
