import html
import json
import requests
import time
import random
from logger_config import logger
from utils import save_to_json
from bs4 import BeautifulSoup
from urllib.parse import urljoin

headers = {
    "authority": "movie.douban.com",
    "method": "GET",
    "path": "/top250?start=225&filter=",
    "scheme": "https",
    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "accept-encoding": "gzip, deflate, br, zstd",
    "accept-language": "zh-CN,zh;q=0.9",
    "cache-control": "max-age=0",
    "priority": "u=0, i",
    "referer": "https://movie.douban.com/top250?start=0&filter=",
    "sec-ch-ua": '"Google Chrome";v="135", "Not-A.Brand";v="8", "Chromium";v="135"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "document",
    "sec-fetch-mode": "navigate",
    "sec-fetch-site": "same-origin",
    "sec-fetch-user": "?1",
    "upgrade-insecure-requests": "1",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0.0.0 Safari/537.36"
}

cookies = {
    "bid": "BicnGaTODSc",
    "_pk_id.100001.4cf6": "50967aad502c6668.1742438034.",
    "__yadk_uid": "L0oVhPqYXyp2Uh9oFc10x6J14Pv7hBP7",
    "ll": "\"118318\"",
    "_vwo_uuid_v2": "DEFFC7408C0D0FF7593040AC4E61FAD64|ac2613ed56fb53ef1acbecb84f610348",
    "__utmv": "30149280.28787",
    "__utmz": "223695111.1743257248.4.2.utmcsr=douban.com|utmccn=(referral)|utmcmd=referral|utmcct=/",
    "dbcl2": "\"287874336:E4zFPH9M/ZM\"",
    "ck": "Ssqk",
    "__utmc": "30149280",
    "push_doumail_num": "0",
    "push_noty_num": "0",
    "__utmz": "30149280.1746267269.14.5.utmcsr=accounts.douban.com|utmccn=(referral)|utmcmd=referral|utmcct=/",
    "frodotk_db": "\"2edb04f0ec28e2608c910ed2c47aa720\"",
    "__utmc": "223695111",
    "6333762c95037d16": "qUu%2FWfyJYhpcVZYKonSNFmA1qAmSIqg5VHeuGNnnwWf69d7a4sc8TG7%2BF3m%2FqaGXpVgADZMARv4FgIZT4lzNMCZRE8teP0PAbHlav1EDFHohe%2B3cePA%2FxN0W3Nyqortqm6FXr0aY4Y6If%2BqyU7u4DwLgkSnlFw3j2RZvvWhtHfrsjA%2BbbHYowoZtiJ34I2jiQV11t13vBXdDeqMSJd0OFXuISCWRjmwXh3c94rOThyZoijlJpoHp4m8uvG63VxQr6HluUxbSPTn0IYNZYw98PF2N95Is7DcdWapbTsjTh%2FpEmtwKeZCxAA%3D%3D",
    "_TDID_CK": "1746339242707",
    "_pk_ref.100001.4cf6": "%5B%22%22%2C%22%22%2C1747096418%2C%22https%3A%2F%2Fwww.douban.com%2F%22%5D",
    "__utma": "30149280.1157961671.1742438035.1746850939.1747096418.23",
    "__utma": "223695111.116495806.1742438035.1746347921.1747096418.11",
    "ap_v": "0,6.0"
}

base_url = "https://movie.douban.com/top250"

def get_movie_comments(url,maxpage=4):
    try:
        comments = []
        for i in range(1, maxpage+1):
            page_url=urljoin(url, f"?start={(i-1)*20}&limit=20&status=P")
            page_response = requests.get(page_url, headers=headers, cookies=cookies)
            page_response.raise_for_status()
            page_soup = BeautifulSoup(page_response.text, 'html.parser')
            time.sleep(random.uniform(1, 2))
            items = page_soup.find_all('div', class_='comment')
            for comment in items:
                comment_text = comment.find('span', class_='short').text.strip() if comment.find('span', class_='short').text.strip() else None
                reviewer = comment.find('span', class_='comment-info').find('a').text.strip() if comment.find('span', class_='comment-info').find('a') else None
                comment_info={
                    'reviewer': reviewer,
                    'content': comment_text
                }
                comments.append(comment_info)
        return comments
    except Exception as e:
        logger.error(f"获取评论失败: {e}")
        return []

def get_movie_info(url):
    try:
        # path="./output/movie.json"
        response = requests.get(url, headers=headers, cookies=cookies)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        items = soup.find_all('div', class_='item')
        movies = []
        for item in items:
            movie_name = item.find('span', class_='title').text.strip()
            movie_rating = item.find('span', class_='rating_num').text.strip()
            movie_id=item.find('a')['href'].split('/')[-2]
            movie_info = {
                'movie_name': movie_name,
                'movie_rating': movie_rating,
                'movie_id' : movie_id,
            }
            # info = item.find('div', class_="bd").find('p', class_='').text.strip() if item.find('div', class_="bd").text.strip() else None
            # link = item.find('a')['href']
            movie_url=f"https://movie.douban.com/subject/{movie_id}/"
            movie_resp=requests.get(movie_url, headers=headers, cookies=cookies)
            movie_resp.raise_for_status()
            movie_soup=BeautifulSoup(movie_resp.text, 'html.parser')
            wrapper_element = movie_soup.find(id="wrapper")
            info_element = wrapper_element.select_one("#content #info")
            elements=info_element.find_all('span', class_='pl')
            for element in elements:
                name=element.text.strip()
                # print(name)
                if name=="制片国家/地区:" or name=="语言:" or name=="又名:" or name=="IMDb:":
                    continue
                text=''
                attrs=element.next_sibling.next_sibling.text.strip()
                print(attrs)
                text+=attrs.strip()
                # while attrs:
                #     text+=attrs.strip()+'/'
                #     attrs=attrs.next_sibling.next_sibling
                movie_info[name]=text.strip()
            comment_Link=f"https://movie.douban.com/subject/{movie_id}/comments"
            time.sleep(random.uniform(1, 2))
            comment_list = get_movie_comments(comment_Link)
            movie_info['comment_list'] = comment_list
            movies.append(movie_info)
        # save_to_json(movies, path)
        return movies
    except Exception as e:
        logger.error(f"获取电影信息失败: {e}")
        return []

def crawl_multiple_pages(start_page, end_page):
    all_movies = []
    for page in range(start_page, end_page + 1):
        url = f"{base_url}?start={(page-1) * 25}&filter="
        logger.info(f"正在爬取第 {page} 页: {url}")
        movies = get_movie_info(url)
        all_movies.extend(movies)
        save_to_json(all_movies, "./output/movie.json")
        time.sleep(random.uniform(0.5, 1))
    return all_movies

if __name__ == "__main__":
    headers["Accept-Encoding"] = "identity"
    movies = crawl_multiple_pages(1, 1)