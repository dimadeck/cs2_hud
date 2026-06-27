import re
from typing import Optional

from bs4 import BeautifulSoup


def parse_account_page(html: str):
    soup = BeautifulSoup(html, "html.parser")

    created_date = None
    rows = soup.select(".ao-rows .ao-row")
    for row in rows:
        label = row.select_one(".ao-label")
        val = row.select_one(".ao-val")
        if label and val:
            if label.get_text(strip=True) == "Created":
                created_date = val.get_text(strip=True)
                break

    lifetime_hours_elem = soup.select_one(".ao-steam-hero .num")
    lifetime_hours = lifetime_hours_elem.get_text(strip=True) if lifetime_hours_elem else None

    recent_hours_elem = soup.select_one(".ao-steam-hero-right .num2")
    if recent_hours_elem:
        recent_hours = recent_hours_elem.get_text(strip=True).replace("+", "")
    else:
        recent_hours = None

    steam_trust = None
    faceit_trust = None

    trust_bars = soup.select(".ao-trust-bar")
    for bar in trust_bars:
        label_span = bar.select_one(".ao-trust-bar-label")
        value_span = bar.select_one(".ao-trust-bar-val")
        if not label_span or not value_span:
            continue
        label_text = label_span.get_text(strip=True)
        val_text = value_span.get_text(strip=True)

        if "Steam" in label_text:
            steam_trust = val_text
        elif "FACEIT" in label_text:
            faceit_trust = val_text

    return {
        "faceit_registration_date": created_date,
        "lifetime_cs2_hours": lifetime_hours,
        "hours_last_2_weeks": recent_hours,
        "trust_steam": steam_trust,
        "trust_faceit": faceit_trust,
    }


def parse_hubs(html: str) -> dict[str, int | float | None]:
    soup = BeautifulSoup(html, "html.parser")

    rows = soup.select("table.maps_table tbody tr.maps_tr")
    target_title = "CS2 5v5 EU - default | FACEIT"

    for row in rows:
        # Ищем span с title="CS2 5v5 EU - default | FACEIT" — это самый надёжный маркер
        span = row.select_one("span.hub-cell[title]")
        if not span:
            continue

        title = span.get("title", "")
        if title != target_title:
            continue

        # Теперь, когда строка найдена, берём ячейки по классам колонок
        def get_td(class_suffix: str) -> Optional[str]:
            el = row.select_one(f"td.stats_td.num.col-{class_suffix}")
            return el.get_text(strip=True) if el else None

        m_text = get_td("matches")
        w_text = get_td("won")
        l_text = get_td("lost")
        wr_text = get_td("winrate")
        k_text = get_td("avgk")
        d_text = get_td("avgd")
        hs_text = get_td("hsp")
        kpr_text = get_td("kpr")

        def to_float(val: Optional[str]) -> Optional[float]:
            if val is None:
                return None
            try:
                return float(val.replace(",", "."))
            except ValueError:
                return None

        def to_int(val: Optional[str]) -> Optional[int]:
            if val is None:
                return None
            try:
                return int(float(val.replace(",", ".")))
            except ValueError:
                return None

        return {
            "matches": to_int(m_text),
            "wins": to_int(w_text),
            "loses": to_int(l_text),
            "win_rate": to_float(wr_text),
            "kills": to_float(k_text),
            "deaths": to_float(d_text),
            "headshots": to_float(hs_text),
            "kills_per_round": to_float(kpr_text),
        }

    return {}


def parse_player_info(html: str) -> dict[str, str | int | float]:
    soup = BeautifulSoup(html, "html.parser")

    # Nickname
    nickname_el = soup.find("h1", class_="ov-name")
    nickname = nickname_el.get_text(strip=True) if nickname_el else None

    # Avatar URL
    avatar_img = soup.select_one("img.stats_profile_avatar.ov-avatar")
    avatar_url = avatar_img["src"] if avatar_img and avatar_img.has_attr("src") else None

    # ELO card (ищем первую карточку с заголовком "ELO")
    card = None
    for article in soup.select("article.stat-card"):
        title = article.select_one(".stat-card__title")
        if title and title.get_text(strip=True) == "ELO":
            card = article
            break

    if not card:
        return None

    # Основной ELO
    main_elo_el = card.select_one(".stat-card__value")
    elo = None
    if main_elo_el:
        text = main_elo_el.get_text(strip=True).replace(",", ".")
        try:
            elo = int(text) if "." not in text else float(text)
        except ValueError:
            pass

    # Вспомогательные ELO (Highest / Lowest / Avg)
    def get_elo_sub(label: str) -> Optional[float]:
        for row in card.select(".stat-card__sub .sub-row"):
            cells = row.find_all("span")
            if len(cells) >= 2 and cells[0].get_text(strip=True) == label:
                val_text = cells[1].get_text(strip=True).replace(",", ".")
                try:
                    return int(val_text) if "." not in val_text else float(val_text)
                except ValueError:
                    return None
        return None

    highest_elo = get_elo_sub("Highest ELO")
    lowest_elo = get_elo_sub("Lowest ELO")
    avg_elo = get_elo_sub("Avg. ELO")

    # Level (из картинки lvlX.svg)
    level_img = soup.select_one("img.ov-level[src*='/levels/lvl']")
    level = None
    if level_img:
        src = level_img.get("src", "")
        m = re.search(r"/lvl(\d+)\.svg$", src)
        if m:
            level = int(m.group(1))

    result = {
        "nickname": nickname,
        "avatar_url": avatar_url,
        "elo": elo,
        "level": level,
        "highest_elo": highest_elo,
        "lowest_elo": lowest_elo,
        "avg_elo": avg_elo,
    }

    return result
