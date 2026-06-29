import requests

API = "https://api.telegram.org/bot"


class TelegramAPI:
    def __init__(
        self,
        token: str,
        chat_id: str,
        proxy: str | None = None,
    ) -> None:
        self._url = f"{API}{token}"
        self._chat_id = chat_id
        self._proxies = {"https": proxy} if proxy else None

    def send_message(self, msg: str) -> None:
        res = requests.post(
            f"{self._url}/sendMessage",
            json={"text": msg, "chat_id": self._chat_id},
            proxies=self._proxies,
        )
        res.raise_for_status()
