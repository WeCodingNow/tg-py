import requests

API = "https://api.telegram.org/bot"
PROXY = "localhost:3128"


class TelegramAPI:
    def __init__(
        self,
        token: str,
        chat_id: str,
    ) -> None:
        self._url = f"{API}{token}"
        self._chat_id = chat_id

    def send_message(self, msg: str):
        requests.post(
            f"{self._url}/sendMessage",
            json={"text": msg, "chat_id": self._chat_id},
            proxies={"socks5": PROXY},
        ).raise_for_status()
