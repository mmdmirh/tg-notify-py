"""TG-Notify client for sending messages to Telegram."""

import os
from typing import Optional

import requests


class TGNotifyError(Exception):
    """Base exception for TG-Notify errors."""
    pass


class TGNotifyConfigError(TGNotifyError):
    """Raised when required configuration is missing."""
    pass


class TGNotifyAPIError(TGNotifyError):
    """Raised when the Telegram API returns an error."""

    def __init__(self, message: str, status_code: int = None, response_body: str = None):
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body


class TGNotify:
    """
    A lightweight client for sending notifications to Telegram.

    Usage:
        >>> from tg_notify import TGNotify
        >>>
        >>> # Initialize with credentials
        >>> notifier = TGNotify(bot_token="YOUR_TOKEN", chat_id="YOUR_CHAT_ID")
        >>>
        >>> # Send a simple message
        >>> notifier.send("Hello from my app!")
        >>>
        >>> # Send with app name (shown bold in Telegram)
        >>> notifier.send("Backup complete", app_name="BackupService")
        >>>
        >>> # Use convenience methods
        >>> notifier.info("Server started")
        >>> notifier.warning("High memory usage")
        >>> notifier.error("Database connection failed")
        >>> notifier.success("Deployment finished")
        >>>
        >>> # Or initialize from environment variables
        >>> notifier = TGNotify.from_env()
    """

    TELEGRAM_API_URL = "https://api.telegram.org/bot{token}/sendMessage"
    DEFAULT_TIMEOUT = 10  # seconds

    def __init__(self, bot_token: str, chat_id: str, timeout: int = None):
        """
        Initialize the TG-Notify client.

        Args:
            bot_token: Telegram bot token from @BotFather.
            chat_id: Telegram chat/group/channel ID to send messages to.
            timeout: HTTP request timeout in seconds (default: 10).

        Raises:
            TGNotifyConfigError: If bot_token or chat_id is empty.
        """
        if not bot_token:
            raise TGNotifyConfigError(
                "bot_token is required. Get one from @BotFather on Telegram."
            )
        if not chat_id:
            raise TGNotifyConfigError(
                "chat_id is required. Send a message to your bot and check "
                "https://api.telegram.org/bot<TOKEN>/getUpdates for your chat ID."
            )

        self._bot_token = bot_token
        self._chat_id = str(chat_id)
        self._timeout = timeout or self.DEFAULT_TIMEOUT
        self._api_url = self.TELEGRAM_API_URL.format(token=self._bot_token)

    @classmethod
    def from_env(
        cls,
        token_var: str = "TELEGRAM_BOT_TOKEN",
        chat_id_var: str = "TELEGRAM_CHAT_ID",
        timeout: int = None,
    ) -> "TGNotify":
        """
        Create a TGNotify instance from environment variables.

        Args:
            token_var: Environment variable name for the bot token (default: TELEGRAM_BOT_TOKEN).
            chat_id_var: Environment variable name for the chat ID (default: TELEGRAM_CHAT_ID).
            timeout: HTTP request timeout in seconds.

        Returns:
            A configured TGNotify instance.

        Raises:
            TGNotifyConfigError: If the required environment variables are not set.
        """
        bot_token = os.environ.get(token_var)
        chat_id = os.environ.get(chat_id_var)

        if not bot_token:
            raise TGNotifyConfigError(
                f"Environment variable '{token_var}' is not set. "
                f"Get a bot token from @BotFather on Telegram."
            )
        if not chat_id:
            raise TGNotifyConfigError(
                f"Environment variable '{chat_id_var}' is not set. "
                f"Send a message to your bot and check "
                f"https://api.telegram.org/bot<TOKEN>/getUpdates for your chat ID."
            )

        return cls(bot_token=bot_token, chat_id=chat_id, timeout=timeout)

    def send(self, message: str, app_name: Optional[str] = None, parse_mode: str = "Markdown") -> dict:
        """
        Send a message to Telegram.

        Args:
            message: The message text to send.
            app_name: Optional application name (displayed as bold prefix).
            parse_mode: Telegram parse mode ("Markdown", "HTML", or None).

        Returns:
            The Telegram API response as a dict.

        Raises:
            TGNotifyError: If the message is empty.
            TGNotifyAPIError: If the Telegram API returns an error.
        """
        if not message:
            raise TGNotifyError("Message cannot be empty.")

        # Format with app name if provided
        formatted_message = message
        if app_name:
            if parse_mode == "Markdown":
                formatted_message = f"*{app_name}*\n{message}"
            elif parse_mode == "HTML":
                formatted_message = f"<b>{app_name}</b>\n{message}"
            else:
                formatted_message = f"[{app_name}]\n{message}"

        payload = {
            "chat_id": self._chat_id,
            "text": formatted_message,
        }
        if parse_mode:
            payload["parse_mode"] = parse_mode

        try:
            response = requests.post(
                self._api_url,
                json=payload,
                timeout=self._timeout,
            )
        except requests.RequestException as e:
            raise TGNotifyAPIError(f"Failed to send request to Telegram: {e}")

        if response.status_code != 200:
            raise TGNotifyAPIError(
                f"Telegram API returned status {response.status_code}: {response.text}",
                status_code=response.status_code,
                response_body=response.text,
            )

        return response.json()

    def info(self, message: str, app_name: Optional[str] = None) -> dict:
        """Send an info-level notification (ℹ️ prefix)."""
        return self.send(f"ℹ️ {message}", app_name=app_name)

    def warning(self, message: str, app_name: Optional[str] = None) -> dict:
        """Send a warning-level notification (⚠️ prefix)."""
        return self.send(f"⚠️ {message}", app_name=app_name)

    def error(self, message: str, app_name: Optional[str] = None) -> dict:
        """Send an error-level notification (🔴 prefix)."""
        return self.send(f"🔴 {message}", app_name=app_name)

    def success(self, message: str, app_name: Optional[str] = None) -> dict:
        """Send a success notification (✅ prefix)."""
        return self.send(f"✅ {message}", app_name=app_name)

    def __repr__(self) -> str:
        return f"TGNotify(chat_id='{self._chat_id}')"
