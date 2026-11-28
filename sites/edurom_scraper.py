#
# Company - > Edurom
# Link -> https://www.edurom.ro/it-jobs/
#
from A_OO_get_post_soup_update_dec import update_peviitor_api
from L_00_logo import update_logo
from bs4 import BeautifulSoup
from _county import get_county
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

DEFAULT_CITY = 'Bucuresti'

CITY_MAP = {
    'Bucharest': 'Bucuresti',
    'Cluj': 'Cluj-Napoca',
    'Iasi': 'Iasi',
    'Timisoara': 'Timisoara',
}


def get_driver():
    options = Options()
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option('excludeSwitches', ['enable-automation'])
    options.add_experimental_option('useAutomationExtension', False)
    options.add_argument('--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    driver = webdriver.Chrome(options=options)
    driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
        'source': "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    })
    return driver


def parse_location(loc_div):
    if not loc_div:
        return DEFAULT_CITY, 'on-site'

    terms = [t.text.strip() for t in loc_div.find_all('span', class_='awsm-job-specification-term')]

    job_type = 'on-site'
    cities = []

    for term in terms:
        lower = term.lower()
        if 'remote' in lower:
            job_type = 'remote'
        elif 'hybrid' in lower:
            job_type = 'hybrid'
        else:
            mapped = CITY_MAP.get(term, term)
            cities.append(mapped)

    city = cities[0] if cities else DEFAULT_CITY
    return city, job_type


def load_all_jobs(driver):
    WebDriverWait(driver, 20).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, '.awsm-job-listing-item'))
    )

    for _ in range(30):
        buttons = [
            btn for btn in driver.find_elements(By.CSS_SELECTOR, 'a.awsm-load-more-btn')
            if btn.is_displayed()
        ]
        if not buttons:
            break
        before = len(driver.find_elements(By.CSS_SELECTOR, '.awsm-job-listing-item'))
        driver.execute_script('arguments[0].click();', buttons[0])
        try:
            WebDriverWait(driver, 15).until(
                lambda d: len(d.find_elements(By.CSS_SELECTOR, '.awsm-job-listing-item')) > before
            )
        except Exception:
            break


def get_jobs():
    list_jobs = []
    driver = get_driver()

    try:
        driver.get('https://www.edurom.ro/it-jobs/')
        load_all_jobs(driver)
        soup = BeautifulSoup(driver.page_source, 'lxml')
    finally:
        driver.quit()

    jobs = soup.find_all('div', class_='awsm-job-listing-item')

    for job in jobs:
        if 'awsm-job-filled-item' in job.get('class', []):
            continue

        title_el = job.find('h2', class_='awsm-job-post-title')
        link_el = job.find('a', class_='awsm-job-item')
        loc_div = job.find('div', class_='awsm-job-specification-item awsm-job-specification-job-location')

        if not title_el or not link_el:
            continue

        title = title_el.text.strip()
        job_link = link_el['href']
        city, job_type = parse_location(loc_div)

        list_jobs.append({
            "job_title": title,
            "job_link": job_link,
            "company": "Edurom",
            "country": "Romania",
            "city": city,
            "county": get_county(city),
            "remote": job_type
        })

    return list_jobs


@update_peviitor_api
def scrape_and_update_peviitor(company_name, data_list):
    """
    Update data on peviitor API!
    """

    return data_list


company_name = 'Edurom'
data_list = get_jobs()
scrape_and_update_peviitor(company_name, data_list)

print(update_logo('Edurom',
                  'https://images.crunchbase.com/image/upload/c_lpad,h_170,w_170,f_auto,b_white,q_auto:eco,dpr_1/v1460910381/o5sxwffz8lb8h6dpbs2b.png'
                  ))
