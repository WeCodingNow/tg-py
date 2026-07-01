import json

import pytest
import requests
import responses

from tg_py.api import TelegramAPI

TOKEN = "testtoken123"
CHAT_ID = "99999"
SEND_URL = f"https://api.telegram.org/bot{TOKEN}/sendMessage"


@responses.activate
def test_send_message_posts_to_correct_url():
    responses.add(responses.POST, SEND_URL, json={"ok": True}, status=200)
    TelegramAPI(token=TOKEN, chat_id=CHAT_ID).send_message("hi")
    assert len(responses.calls) == 1
    assert responses.calls[0].request.url == SEND_URL


@responses.activate
def test_send_message_payload():
    responses.add(responses.POST, SEND_URL, json={"ok": True}, status=200)
    TelegramAPI(token=TOKEN, chat_id=CHAT_ID).send_message("hello world")
    payload = json.loads(responses.calls[0].request.body)
    assert payload["text"] == "hello world"
    assert payload["chat_id"] == CHAT_ID


@responses.activate
def test_send_message_raises_on_http_error():
    responses.add(responses.POST, SEND_URL, json={"ok": False}, status=400)
    with pytest.raises(requests.HTTPError):
        TelegramAPI(token=TOKEN, chat_id=CHAT_ID).send_message("hi")


def test_proxy_stored_when_provided():
    api = TelegramAPI(token=TOKEN, chat_id=CHAT_ID, proxy="socks5h://localhost:3128")
    assert api._proxies == {"https": "socks5h://localhost:3128"}


def test_no_proxy_by_default():
    api = TelegramAPI(token=TOKEN, chat_id=CHAT_ID)
    assert api._proxies is None


@responses.activate
def test_send_message_with_proxy_configured():
    responses.add(responses.POST, SEND_URL, json={"ok": True}, status=200)
    TelegramAPI(token=TOKEN, chat_id=CHAT_ID, proxy="socks5h://localhost:3128").send_message("hi")
    assert len(responses.calls) == 1
