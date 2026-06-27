import json

from faceit_stat.client import FaceitClient
from faceit_stat.html_parser import parse_account_page, parse_hubs, parse_player_info

STEAM_ID = 76561199125691575

def get_stat(steam_id: int) -> dict[str, int | float | None]:
    client = FaceitClient()
    result = {'steam_id': steam_id}
    stat_html = client.get_stats_data(steam_id)
    stat_stat = parse_player_info(html=stat_html)
    result.update(stat_stat)

    hubs_html = client.get_hubs_data(steam_id)
    hubs_stat = parse_hubs(html=hubs_html)
    result.update(hubs_stat)
    account_html = client.get_account_data(steam_id)
    account_stat = parse_account_page(html=account_html)
    result.update(account_stat)


    return result



def main():
    print(get_stat(76561199125691575))

if __name__ == '__main__':
    main()