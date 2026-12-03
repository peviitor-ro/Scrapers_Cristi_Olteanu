#
# Company - > Kambi
# Link -> https://www.kambi.com/working-at-kambi/
#
from A_OO_get_post_soup_update_dec import update_peviitor_api,DEFAULT_HEADERS
from L_00_logo import update_logo
from bs4 import BeautifulSoup
import requests
from _county import get_county


COUNTRY_BY_CITY = {
    'București': 'Romania',
    'Manila': 'Philippines',
    'Makati': 'Philippines',
    'Stockholm': 'Sweden',
    'Uppsala': 'Sweden',
    'London': 'United Kingdom',
    'Malta': 'Malta',
    'Philadelphia': 'United States',
    'Sydney': 'Australia',
    'Copenhagen': 'Denmark',
}


def get_jobs():

    list_jobs = []

    response = requests.get('https://kambi.teamtailor.com/jobs', headers=DEFAULT_HEADERS, timeout=30)
    soup = BeautifulSoup(response.text, 'html.parser')

    for job in soup.find_all('li', class_='w-full'):
        link_elem = job.find('a', href=lambda href: href and '/jobs/' in href)
        if not link_elem:
            continue

        title = link_elem.get_text(' ', strip=True)
        link = link_elem.get('href', '')

        meta = job.find('div', class_='text-md')
        meta_parts = [
            part.strip()
            for part in meta.get_text('|', strip=True).split('|')
            if part.strip() and part.strip() != '·'
        ] if meta else []

        location = meta_parts[1] if len(meta_parts) > 1 else ''
        work_model = meta_parts[-1].lower() if meta_parts else ''

        if 'remote' in work_model:
            remote_type = 'remote'
        elif 'hybrid' in work_model:
            remote_type = 'hybrid'
        else:
            remote_type = 'on-site'

        # Extract first city
        if ';' in location:
            city = location.split(';')[0].strip()
        elif '/' in location:
            city = location.split('/')[0].strip()
        elif ',' in location:
            city = location.split(',')[0].strip()
        else:
            city = location.strip()

        city_translations = {
            'Bucharest': 'București',
        }
        city = city_translations.get(city, city)

        country = COUNTRY_BY_CITY.get(city, "Romania")

        list_jobs.append({
            "job_title": title,
            "job_link": link,
            "company": "Kambi",
            "country": country,
            "city": city,
            "county": get_county(city),
            "remote": remote_type
        })

    return list_jobs


@update_peviitor_api
def scrape_and_update_peviitor(company_name, data_list):
    """
    Update data on peviitor API!
    """

    return data_list


company_name = 'Kambi'
data_list = get_jobs()
scrape_and_update_peviitor(company_name, data_list)

print(update_logo('Kambi',
                  'https://s101-recruiting.cdn.greenhouse.io/external_greenhouse_job_boards/logos/400/043/510/resized/Kambi_Logo_2023.png?1673968948'
                  ))

