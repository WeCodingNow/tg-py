from unittest.mock import MagicMock

import pytest

from tg_py.interactive import Answer, Choices, setup_tg_client


def _mock_client(return_value="Do stuff 1"):
    client = MagicMock()
    client.poll_for_answer.return_value = return_value
    return client


def test_choices_with_buttons_sends_keyboard():
    client = _mock_client("Do stuff 1")
    result = Choices(["Do stuff 1", "Do stuff 2"], message="What?", client=client).execute()
    assert result == "Do stuff 1"
    client.send_message_with_keyboard.assert_called_once_with("What?", ["Do stuff 1", "Do stuff 2"])
    client.send_message.assert_not_called()


def test_choices_polls_with_correct_args():
    client = _mock_client("Do stuff 2")
    Choices(["Do stuff 1", "Do stuff 2"], strict=True, client=client).execute()
    client.poll_for_answer.assert_called_once_with(choices=["Do stuff 1", "Do stuff 2"], strict=True)


def test_choices_without_buttons_sends_plain_message():
    client = _mock_client("A")
    Choices(["A", "B"], message="Pick", buttons=False, client=client).execute()
    client.send_message.assert_called_once_with("Pick")
    client.send_message_with_keyboard.assert_not_called()


def test_choices_non_strict_passed_through():
    client = _mock_client("custom")
    Choices(["A", "B"], strict=False, client=client).execute()
    client.poll_for_answer.assert_called_once_with(choices=["A", "B"], strict=False)


def test_answer_sends_message_and_polls_freeform():
    client = _mock_client("the reply")
    result = Answer("What should I do?", client=client).execute()
    assert result == "the reply"
    client.send_message.assert_called_once_with("What should I do?")
    client.poll_for_answer.assert_called_once_with(choices=None, strict=False)


def test_setup_tg_client_reads_env(monkeypatch):
    monkeypatch.setenv("TG_BOT_TOKEN", "mytoken")
    monkeypatch.setenv("TG_CHAT_ID", "42")
    monkeypatch.delenv("TG_PROXY", raising=False)
    client = setup_tg_client()
    assert "mytoken" in client._url
    assert client._chat_id == "42"
    assert client._proxies is None


def test_setup_tg_client_with_proxy_env(monkeypatch):
    monkeypatch.setenv("TG_BOT_TOKEN", "t")
    monkeypatch.setenv("TG_CHAT_ID", "1")
    monkeypatch.setenv("TG_PROXY", "socks5h://localhost:3128")
    client = setup_tg_client()
    assert client._proxies == {"https": "socks5h://localhost:3128"}


def test_setup_tg_client_explicit_args(monkeypatch):
    monkeypatch.delenv("TG_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TG_CHAT_ID", raising=False)
    client = setup_tg_client(token="tok", chat_id="9", proxy="socks5h://proxy:1080")
    assert "tok" in client._url
    assert client._chat_id == "9"
    assert client._proxies == {"https": "socks5h://proxy:1080"}


def test_setup_tg_client_missing_env_raises(monkeypatch):
    monkeypatch.delenv("TG_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TG_CHAT_ID", raising=False)
    with pytest.raises(KeyError):
        setup_tg_client()
