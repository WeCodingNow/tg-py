import requests

API = "https://api.telegram.org/bot"


class TelegramAPI:
    # Telegram's hard cap is 4096 chars; keep a safety margin.
    MAX_MESSAGE_LENGTH = 4000
    REQUEST_TIMEOUT_SECONDS = 10

    def __init__(
        self,
        token: str,
        chat_id: str,
        proxy: str | None = None,
    ) -> None:
        self._url = f"{API}{token}"
        self._chat_id = chat_id
        self._proxies = {"https": proxy} if proxy else None

    def send_message(self, msg: str, *, parse_mode: str | None = None) -> None:
        payload: dict = {"text": msg[: self.MAX_MESSAGE_LENGTH], "chat_id": self._chat_id}
        if parse_mode:
            payload["parse_mode"] = parse_mode
        res = requests.post(
            f"{self._url}/sendMessage",
            json=payload,
            proxies=self._proxies,
            timeout=self.REQUEST_TIMEOUT_SECONDS,
        )
        res.raise_for_status()

    def send_message_with_keyboard(
        self, msg: str, choices: list[str], *, parse_mode: str | None = None
    ) -> int:
        keyboard = {"inline_keyboard": [[{"text": c, "callback_data": c}] for c in choices]}
        payload: dict = {
            "text": msg[: self.MAX_MESSAGE_LENGTH],
            "chat_id": self._chat_id,
            "reply_markup": keyboard,
        }
        if parse_mode:
            payload["parse_mode"] = parse_mode
        res = requests.post(
            f"{self._url}/sendMessage",
            json=payload,
            proxies=self._proxies,
            timeout=self.REQUEST_TIMEOUT_SECONDS,
        )
        res.raise_for_status()
        return res.json()["result"]["message_id"]

    def get_updates(self, offset: int | None = None, timeout: int = 30) -> list[dict]:
        params: dict = {"timeout": timeout}
        if offset is not None:
            params["offset"] = offset
        res = requests.get(
            f"{self._url}/getUpdates",
            params=params,
            proxies=self._proxies,
            timeout=timeout + 5,
        )
        res.raise_for_status()
        return res.json()["result"]

    def answer_callback_query(self, callback_query_id: str) -> None:
        res = requests.post(
            f"{self._url}/answerCallbackQuery",
            json={"callback_query_id": callback_query_id},
            proxies=self._proxies,
            timeout=self.REQUEST_TIMEOUT_SECONDS,
        )
        res.raise_for_status()

    def poll_for_answer(
        self,
        choices: list[str] | None = None,
        strict: bool = True,
        poll_timeout: int = 30,
    ) -> str:
        updates = self.get_updates(timeout=0)
        offset: int | None = (max(u["update_id"] for u in updates) + 1) if updates else None

        while True:
            updates = self.get_updates(offset=offset, timeout=poll_timeout)
            for update in updates:
                offset = update["update_id"] + 1

                if "callback_query" in update:
                    cq = update["callback_query"]
                    if str(cq["message"]["chat"]["id"]) == str(self._chat_id):
                        data = cq["data"]
                        self.answer_callback_query(cq["id"])
                        if choices is None or data in choices or not strict:
                            return data

                elif "message" in update:
                    msg = update["message"]
                    if str(msg["chat"]["id"]) == str(self._chat_id) and "text" in msg:
                        text = msg["text"]
                        if choices is None or not strict or text in choices:
                            return text
