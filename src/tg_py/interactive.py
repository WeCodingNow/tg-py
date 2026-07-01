from __future__ import annotations

import os

from tg_py.api import TelegramAPI


def setup_tg_client(
    token: str | None = None,
    chat_id: str | None = None,
    proxy: str | None = None,
) -> TelegramAPI:
    return TelegramAPI(
        token=token or os.environ["TG_BOT_TOKEN"],
        chat_id=chat_id or os.environ["TG_CHAT_ID"],
        proxy=proxy or os.environ.get("TG_PROXY"),
    )


class Choices:
    def __init__(
        self,
        choices: list[str],
        message: str = "",
        buttons: bool = True,
        strict: bool = True,
        client: TelegramAPI | None = None,
    ) -> None:
        self._choices = choices
        self._message = message
        self._buttons = buttons
        self._strict = strict
        self._client = client or setup_tg_client()

    def execute(self) -> str:
        if self._buttons:
            self._client.send_message_with_keyboard(self._message, self._choices)
        else:
            self._client.send_message(self._message)
        return self._client.poll_for_answer(choices=self._choices, strict=self._strict)


class Answer:
    def __init__(
        self,
        message: str,
        client: TelegramAPI | None = None,
    ) -> None:
        self._message = message
        self._client = client or setup_tg_client()

    def execute(self) -> str:
        self._client.send_message(self._message)
        return self._client.poll_for_answer(choices=None, strict=False)
