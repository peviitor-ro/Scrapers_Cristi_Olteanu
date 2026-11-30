#
# Company - > danieli
# Link -> https://www.danieli.com/en/career/romania.htm
#
from A_OO_get_post_soup_update_dec import update_peviitor_api, DEFAULT_HEADERS
from L_00_logo import update_logo
import requests
from bs4 import BeautifulSoup
import re
from _county import get_county


def _extract_city(job_link, title):
    text = f"{job_link} {title}".lower()
    if "cluj" in text:
        return "Cluj-Napoca"
    match = re.search(r"-([a-z]+(?:-[a-z]+)*)-ro(?:/|$)", job_link, re.I)
    if match:
        city = match.group(1).replace("-", " ").title()
        if city.lower() == "cluj napoca":
            return "Cluj-Napoca"
        return city
    return "Cluj-Napoca"


def get_jobs():

    list_jobs = []

    try:
        response = requests.get(
            "https://www.danieli.com/en/career/romania.htm",
            timeout=15,
        )
        if response.status_code != 200:
            return list_jobs

        soup = BeautifulSoup(response.text, "lxml")
        seen_links = set()

        for anchor in soup.select('a[href*="ncoreplat.com/jobposition"]'):
            link = anchor.get("href", "").strip()
            title = anchor.get_text(" ", strip=True)
            if not link or not title or link in seen_links:
                continue

            seen_links.add(link)
            city = _extract_city(link, title)

            list_jobs.append(
                {
                    "job_title": title,
                    "job_link": link,
                    "company": "danieli",
                    "country": "Romania",
                    "city": city,
                    "county": get_county(city),
                    "remote": "on-site",
                }
            )
    except Exception as e:
        print(f"Error fetching Danieli jobs: {e}")

    return list_jobs


@update_peviitor_api
def scrape_and_update_peviitor(company_name, data_list):
    """
    Update data on peviitor API!
    """
    return data_list

company_name = 'danieli'
data_list = get_jobs()
scrape_and_update_peviitor(company_name, data_list)

print(update_logo('danieli',
                  'https://www.danieli.com/media/assets/logo_danieli.svg'
                  ))


