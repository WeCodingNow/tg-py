import responses
from click.testing import CliRunner

from tg_py.cli import cli

TOKEN = "testtoken123"
CHAT_ID = "99999"
SEND_URL = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
UPDATES_URL = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
ANSWER_CQ_URL = f"https://api.telegram.org/bot{TOKEN}/answerCallbackQuery"


def _cq_update(update_id: int, data: str) -> dict:
    return {
        "update_id": update_id,
        "callback_query": {
            "id": "cq1",
            "data": data,
            "message": {"message_id": 1, "chat": {"id": int(CHAT_ID)}},
        },
    }


def _msg_update(update_id: int, text: str) -> dict:
    return {
        "update_id": update_id,
        "message": {"message_id": 2, "text": text, "chat": {"id": int(CHAT_ID)}},
    }


@responses.activate
def test_cli_sends_message_with_flags():
    responses.add(responses.POST, SEND_URL, json={"ok": True}, status=200)
    result = CliRunner().invoke(cli, ["hello", "--token", TOKEN, "--chat_id", CHAT_ID])
    assert result.exit_code == 0
    assert len(responses.calls) == 1


@responses.activate
def test_cli_reads_env_vars():
    responses.add(responses.POST, SEND_URL, json={"ok": True}, status=200)
    result = CliRunner().invoke(
        cli,
        ["hello"],
        env={"TG_BOT_TOKEN": TOKEN, "TG_CHAT_ID": CHAT_ID},
    )
    assert result.exit_code == 0
    assert len(responses.calls) == 1


@responses.activate
def test_cli_proxy_flag():
    responses.add(responses.POST, SEND_URL, json={"ok": True}, status=200)
    result = CliRunner().invoke(
        cli,
        ["hello", "--token", TOKEN, "--chat_id", CHAT_ID, "--proxy", "socks5h://localhost:3128"],
    )
    assert result.exit_code == 0
    assert len(responses.calls) == 1


@responses.activate
def test_cli_proxy_env_var():
    responses.add(responses.POST, SEND_URL, json={"ok": True}, status=200)
    result = CliRunner().invoke(
        cli,
        ["hello", "--token", TOKEN, "--chat_id", CHAT_ID],
        env={"TG_PROXY": "socks5h://localhost:3128"},
    )
    assert result.exit_code == 0
    assert len(responses.calls) == 1


@responses.activate
def test_cli_with_choices_sends_keyboard_and_outputs_selection():
    responses.add(responses.POST, SEND_URL, json={"ok": True, "result": {"message_id": 1}})
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": []})
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": [_cq_update(100, "Do stuff 1")]})
    responses.add(responses.POST, ANSWER_CQ_URL, json={"ok": True})

    result = CliRunner().invoke(
        cli,
        [
            "What? <choices><ch>Do stuff 1</ch><ch>Do stuff 2</ch></choices>",
            "--token", TOKEN,
            "--chat_id", CHAT_ID,
        ],
    )
    assert result.exit_code == 0
    assert result.output.strip() == "Do stuff 1"


@responses.activate
def test_cli_choices_no_strict_accepts_freeform():
    responses.add(responses.POST, SEND_URL, json={"ok": True, "result": {"message_id": 1}})
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": []})
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": [_msg_update(100, "custom answer")]})

    result = CliRunner().invoke(
        cli,
        [
            "Pick <choices><ch>A</ch><ch>B</ch></choices>",
            "--token", TOKEN,
            "--chat_id", CHAT_ID,
            "--no-strict",
        ],
    )
    assert result.exit_code == 0
    assert result.output.strip() == "custom answer"


@responses.activate
def test_cli_choices_output_via_text_message():
    responses.add(responses.POST, SEND_URL, json={"ok": True, "result": {"message_id": 1}})
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": []})
    responses.add(responses.GET, UPDATES_URL, json={"ok": True, "result": [_msg_update(100, "Do stuff 2")]})

    result = CliRunner().invoke(
        cli,
        [
            "Pick <choices><ch>Do stuff 1</ch><ch>Do stuff 2</ch></choices>",
            "--token", TOKEN,
            "--chat_id", CHAT_ID,
        ],
    )
    assert result.exit_code == 0
    assert result.output.strip() == "Do stuff 2"
