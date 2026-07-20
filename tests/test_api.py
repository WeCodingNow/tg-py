import json
from unittest.mock import patch

import pytest
import requests
import responses

from tg_py.api import TelegramAPI

TOKEN = "testtoken123"
CHAT_ID = "99999"
SEND_URL = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
UPDATES_URL = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
ANSWER_CQ_URL = f"https://api.telegram.org/bot{TOKEN}/answerCallbackQuery"


def _cq_update(update_id: int, data: str, cq_id: str = "cq1") -> dict:
    return {
        "update_id": update_id,
        "callback_query": {
            "id": cq_id,
            "data": data,
            "message": {"message_id": 42, "chat": {"id": int(CHAT_ID)}},
        },
    }


def _msg_update(update_id: int, text: str) -> dict:
    return {
        "update_id": update_id,
        "message": {"message_id": 43, "text": text, "chat": {"id": int(CHAT_ID)}},
    }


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
def test_send_message_omits_parse_mode_by_default():
    responses.add(responses.POST, SEND_URL, json={"ok": True}, status=200)
    TelegramAPI(token=TOKEN, chat_id=CHAT_ID).send_message("hello world")
    payload = json.loads(responses.calls[0].request.body)
    assert "parse_mode" not in payload


@responses.activate
def test_send_message_sets_parse_mode_when_given():
    responses.add(responses.POST, SEND_URL, json={"ok": True}, status=200)
    TelegramAPI(token=TOKEN, chat_id=CHAT_ID).send_message("<b>hi</b>", parse_mode="HTML")
    payload = json.loads(responses.calls[0].request.body)
    assert payload["parse_mode"] == "HTML"


@responses.activate
def test_send_message_truncates_long_text():
    responses.add(responses.POST, SEND_URL, json={"ok": True}, status=200)
    long_msg = "x" * (TelegramAPI.MAX_MESSAGE_LENGTH + 500)
    TelegramAPI(token=TOKEN, chat_id=CHAT_ID).send_message(long_msg)
    payload = json.loads(responses.calls[0].request.body)
    assert len(payload["text"]) == TelegramAPI.MAX_MESSAGE_LENGTH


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


@responses.activate
def test_send_message_with_keyboard_payload():
    responses.add(responses.POST, SEND_URL, json={"ok": True, "result": {"message_id": 1}})
    api = TelegramAPI(token=TOKEN, chat_id=CHAT_ID)
    api.send_message_with_keyboard("Pick one", ["A", "B"])
    payload = json.loads(responses.calls[0].request.body)
    assert payload["text"] == "Pick one"
    assert payload["chat_id"] == CHAT_ID
    assert "parse_mode" not in payload
    buttons = payload["reply_markup"]["inline_keyboard"]
    assert buttons == [[{"text": "A", "callback_data": "A"}], [{"text": "B", "callback_data": "B"}]]


@responses.activate
def test_send_message_with_keyboard_sets_parse_mode_when_given():
    responses.add(responses.POST, SEND_URL, json={"ok": True, "result": {"message_id": 1}})
    api = TelegramAPI(token=TOKEN, chat_id=CHAT_ID)
    api.send_message_with_keyboard("<b>Pick one</b>", ["A", "B"], parse_mode="HTML")
    payload = json.loads(responses.calls[0].request.body)
    assert payload["parse_mode"] == "HTML"


@responses.activate
def test_send_message_with_keyboard_truncates_long_text():
    responses.add(responses.POST, SEND_URL, json={"ok": True, "result": {"message_id": 1}})
    api = TelegramAPI(token=TOKEN, chat_id=CHAT_ID)
    long_msg = "x" * (TelegramAPI.MAX_MESSAGE_LENGTH + 500)
    api.send_message_with_keyboard(long_msg, ["A", "B"])
    payload = json.loads(responses.calls[0].request.body)
    assert len(payload["text"]) == TelegramAPI.MAX_MESSAGE_LENGTH


@responses.activate
def test_poll_for_answer_via_callback_query():
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": []})
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": [_cq_update(100, "Do stuff 1")]})
    responses.add(responses.POST, ANSWER_CQ_URL, json={"ok": True})

    result = TelegramAPI(token=TOKEN, chat_id=CHAT_ID).poll_for_answer(choices=["Do stuff 1", "Do stuff 2"])
    assert result == "Do stuff 1"


@responses.activate
def test_poll_for_answer_via_text_message():
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": []})
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": [_msg_update(100, "Do stuff 2")]})

    result = TelegramAPI(token=TOKEN, chat_id=CHAT_ID).poll_for_answer(choices=["Do stuff 1", "Do stuff 2"])
    assert result == "Do stuff 2"


@responses.activate
def test_poll_for_answer_strict_ignores_freeform_then_accepts_choice():
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": []})
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": [_msg_update(100, "something else")]})
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": [_msg_update(101, "Do stuff 1")]})

    result = TelegramAPI(token=TOKEN, chat_id=CHAT_ID).poll_for_answer(
        choices=["Do stuff 1", "Do stuff 2"], strict=True
    )
    assert result == "Do stuff 1"


@responses.activate
def test_poll_for_answer_non_strict_accepts_freeform():
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": []})
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": [_msg_update(100, "freeform answer")]})

    result = TelegramAPI(token=TOKEN, chat_id=CHAT_ID).poll_for_answer(
        choices=["A", "B"], strict=False
    )
    assert result == "freeform answer"


@responses.activate
def test_poll_for_answer_drains_old_updates():
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": [_msg_update(50, "stale")]})
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": [_msg_update(51, "fresh")]})

    result = TelegramAPI(token=TOKEN, chat_id=CHAT_ID).poll_for_answer()
    assert result == "fresh"


@patch("tg_py.api.requests.post")
def test_send_message_passes_request_timeout(mock_post):
    TelegramAPI(token=TOKEN, chat_id=CHAT_ID).send_message("hi")
    assert mock_post.call_args.kwargs["timeout"] == TelegramAPI.REQUEST_TIMEOUT_SECONDS


@patch("tg_py.api.requests.post")
def test_send_message_with_keyboard_passes_request_timeout(mock_post):
    mock_post.return_value.json.return_value = {"result": {"message_id": 1}}
    TelegramAPI(token=TOKEN, chat_id=CHAT_ID).send_message_with_keyboard("Pick one", ["A", "B"])
    assert mock_post.call_args.kwargs["timeout"] == TelegramAPI.REQUEST_TIMEOUT_SECONDS


@patch("tg_py.api.requests.post")
def test_answer_callback_query_passes_request_timeout(mock_post):
    TelegramAPI(token=TOKEN, chat_id=CHAT_ID).answer_callback_query("cq1")
    assert mock_post.call_args.kwargs["timeout"] == TelegramAPI.REQUEST_TIMEOUT_SECONDS

