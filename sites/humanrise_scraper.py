#
# Company - > humanrise
# Link -> https://www.careers-page.com/humanrise
#
from A_OO_get_post_soup_update_dec import update_peviitor_api, DEFAULT_HEADERS
from L_00_logo import update_logo
import requests
from _county import get_county
from _validate_city import validate_city


def normalize_city(city):
    city = validate_city((city or "").strip())
    if isinstance(city, list):
        city = city[0] if city else ""

    city_map = {
        "Bucharest": "Bucuresti",
        "Iasi": "Iasi",
        "Iași": "Iasi",
        "Timișoara": "Timisoara",
        "Cluj-Napoca": "Cluj-Napoca",
        "Alexandria": "Alexandria",
        "Teleorman": "Alexandria",
    }
    return city_map.get(city, city)


def get_jobs():

    job_list = []
    url = "https://core.api.manatal.com/open/v3/career-page/humanrise/jobs/"

    while url:
        response = requests.get(url, headers=DEFAULT_HEADERS, timeout=20)
        response.raise_for_status()
        data = response.json()

        for job in data.get("results", []):
            title = job.get("position_name", "").strip()
            link = "https://www.careers-page.com/humanrise/job/" + job.get("hash", "")

            city = normalize_city(job.get("city") or "")
            if not city:
                location_display = job.get("location_display") or ""
                if "," in location_display:
                    city = normalize_city(location_display.split(",")[0])
                else:
                    city = normalize_city(location_display)

            remote = []
            title_lower = title.lower()
            if job.get("is_remote") is True or "remote" in title_lower:
                remote.append("remote")
            if "hybrid" in title_lower or "hibrid" in title_lower or "hibird" in title_lower:
                remote.append("hybrid")
            if "on-site" in title_lower or "onsite" in title_lower:
                remote.append("on-site")
            if not remote:
                remote = ["on-site"]

            county = get_county(city) if city else []
            if not county and "remote" in remote:
                county = []

            job_list.append({
                "job_title": title,
                "job_link": link,
                "company": "humanrise",
                "country": "Romania",
                "city": city,
                "county": county,
                "remote": remote,
            })

        url = data.get("next")

    return job_list


@update_peviitor_api
def scrape_and_update_peviitor(company_name, data_list):
    """
    Update data on peviitor API!
    """

    return data_list


company_name = 'Humanrise'  # add test comment
data_list = get_jobs()
scrape_and_update_peviitor(company_name, data_list)

print(update_logo('Humanrise',
                  'https://manatal-backend-public-assets.s3.amazonaws.com/media/career_portal_logo_direct_upload/4a183d6c-e742-4b7a-9b2e-3575c6c7ee28_Human%20Rise%20logo%20compact_enclosed.png'
                  ))
