import logging
import os
import time

import vk_api
from vk_api.bot_longpoll import VkBotEventType, VkBotLongPoll


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def main() -> None:
    token = os.environ.get("VK_BOT_TOKEN", "").strip()
    group_id = int(os.environ.get("VK_GROUP_ID", "0"))
    if not token or group_id <= 0:
        raise RuntimeError("Set VK_BOT_TOKEN and VK_GROUP_ID in the hosting panel environment variables")

    while True:
        try:
            session = vk_api.VkApi(token=token)
            api = session.get_api()
            longpoll = VkBotLongPoll(session, group_id, wait=25)
            logging.info("VK bot started for group %s", group_id)
            for event in longpoll.listen():
                if event.type != VkBotEventType.MESSAGE_NEW:
                    continue
                message = (event.obj or {}).get("message") or {}
                text = (message.get("text") or "").strip()
                if text.lower() in ("/help", "!help", "/start", "!start"):
                    api.messages.send(
                        peer_id=int(message["peer_id"]),
                        message="Бот запущен. Настройте команды и обработчики в main.py.",
                        random_id=0,
                    )
        except KeyboardInterrupt:
            raise
        except Exception:
            logging.exception("Long Poll connection failed; retrying in 5 seconds")
            time.sleep(5)


if __name__ == "__main__":
    main()
