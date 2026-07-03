from unittest.mock import MagicMock

from tg_py.interactive import Answer, Choices


def _mock_client(return_value="Do stuff 1"):
    client = MagicMock()
    client.poll_for_answer.return_value = return_value
    return client


def test_choices_with_buttons_sends_keyboard():
    client = _mock_client("Do stuff 1")
    result = Choices(
        ["Do stuff 1", "Do stuff 2"], message="What?", client=client
    ).execute()
    assert result == "Do stuff 1"
    client.send_message_with_keyboard.assert_called_once_with(
        "What?", ["Do stuff 1", "Do stuff 2"]
    )
    client.send_message.assert_not_called()


def test_choices_polls_with_correct_args():
    client = _mock_client("Do stuff 2")
    Choices(["Do stuff 1", "Do stuff 2"], strict=True, client=client).execute()
    client.poll_for_answer.assert_called_once_with(
        choices=["Do stuff 1", "Do stuff 2"], strict=True
    )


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
