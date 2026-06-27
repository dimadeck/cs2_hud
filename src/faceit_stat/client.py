import requests
from typing import Optional

from utils.logger import get_logger

logger = get_logger('faceit_client')


class FaceitClient:
    BASE_URL = "https://ru.faceitanalyser.com"
    def __init__(self):
        self.base_url = self.BASE_URL
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
        })
        logger.info("FaceitClient initialized with base URL: %s", self.base_url)

    def _build_url(self, endpoint: str, steam_id: str) -> str:
        """Формирует полный URL для заданной ручки и steam_id."""
        return f"{self.base_url}/{endpoint.format(steam_id=steam_id)}"

    def fetch_html(self, endpoint_template: str, steam_id: str) -> Optional[str]:
        """
        Выполняет GET-запрос к указанной ручке и возвращает HTML-контент.

        :param endpoint_template: шаблон ручки, например 'account/{steam_id}/cs2'
        :param steam_id: Steam ID игрока
        :return: HTML-контент в виде строки или None при ошибке
        """
        url = self._build_url(endpoint_template, steam_id)
        try:
            logger.debug("Запрос к URL: %s", url)
            response = self.session.get(url, timeout=10)
            response.raise_for_status()  # Выбросит HTTPError для кодов 4xx/5xx

            content_type = response.headers.get("Content-Type", "")
            if "text/html" not in content_type:
                logger.warning("Получен неожиданный Content-Type: %s для URL %s", content_type, url)

            html_content = response.text
            logger.info("Успешно получен HTML для %s (SteamID: %s)", endpoint_template, steam_id)
            return html_content

        except requests.exceptions.HTTPError as e:
            logger.error("HTTP ошибка при запросе к %s (SteamID: %s): %s", endpoint_template, steam_id, e)
            if e.response is not None:
                logger.error("Статус код: %d, Тело ответа: %s", e.response.status_code, e.response.text[:500])
        except requests.exceptions.RequestException as e:
            logger.error("Ошибка соединения при запросе к %s (SteamID: %s): %s", endpoint_template, steam_id, e)
        except Exception as e:
            logger.exception("Непредвиденная ошибка при запросе к %s (SteamID: %s): %s", endpoint_template, steam_id, e)

        return None

    def get_account_data(self, steam_id: int | str):
        return self.fetch_html("account/{steam_id}/cs2", steam_id)

    def get_hubs_data(self, steam_id: int | str):
        return self.fetch_html("hubs/{steam_id}/cs2", steam_id)

    def get_stats_data(self, steam_id: int | str):
        return self.fetch_html("stats/{steam_id}/cs2", steam_id)
