import responses
from click.testing import CliRunner

from tg_py.cli import cli

TOKEN = "testtoken123"
CHAT_ID = "99999"
SEND_URL = f"https://api.telegram.org/bot{TOKEN}/sendMessage"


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
