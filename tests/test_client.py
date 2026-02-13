import unittest
from unittest.mock import patch, MagicMock
import os
import json
from tg_notify import TGNotify
from tg_notify.client import TGNotifyConfigError, TGNotifyAPIError, TGNotifyError

class TestTGNotify(unittest.TestCase):

    def setUp(self):
        self.bot_token = "test_token"
        self.chat_id = "123456"
        self.notifier = TGNotify(self.bot_token, self.chat_id)

    def test_init_validation(self):
        with self.assertRaises(TGNotifyConfigError):
            TGNotify("", "123")
        with self.assertRaises(TGNotifyConfigError):
            TGNotify("token", "")

    @patch.dict(os.environ, {"TELEGRAM_BOT_TOKEN": "env_token", "TELEGRAM_CHAT_ID": "env_chat"})
    def test_from_env(self):
        notifier = TGNotify.from_env()
        self.assertEqual(notifier._bot_token, "env_token")
        self.assertEqual(notifier._chat_id, "env_chat")

    @patch.dict(os.environ, {}, clear=True)
    def test_from_env_missing(self):
        with self.assertRaises(TGNotifyConfigError):
            TGNotify.from_env()

    @patch("requests.post")
    def test_send_basic(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"ok": True}
        mock_post.return_value = mock_response

        self.notifier.send("Hello")

        calls = mock_post.call_args
        url = calls[0]
        kwargs = calls[1]
        
        self.assertIn(self.bot_token, url[0])
        self.assertEqual(kwargs["json"]["chat_id"], self.chat_id)
        self.assertEqual(kwargs["json"]["text"], "Hello")

    @patch("requests.post")
    def test_send_with_app_name(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        self.notifier.send("Hello", app_name="MyApp")

        kwargs = mock_post.call_args[1]
        self.assertEqual(kwargs["json"]["text"], "*MyApp*\nHello")

    @patch("requests.post")
    def test_send_api_error(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.text = "Bad Request"
        mock_post.return_value = mock_response

        with self.assertRaises(TGNotifyAPIError):
            self.notifier.send("Hello")

    @patch("requests.post")
    def test_convenience_methods(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        self.notifier.info("msg")
        self.assertIn("ℹ️ msg", mock_post.call_args_list[-1][1]["json"]["text"])

        self.notifier.error("msg")
        self.assertIn("🔴 msg", mock_post.call_args_list[-1][1]["json"]["text"])

if __name__ == "__main__":
    unittest.main()
