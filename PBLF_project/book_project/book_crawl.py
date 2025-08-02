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
    'authority': 'book.douban.com',
    'method': 'GET',
    'path': '/latest?p=0',
    'scheme': 'https',
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-encoding': 'gzip, deflate, br, zstd',
    'accept-language': 'zh-CN,zh;q=0.9',
    'cache-control': 'no-cache',
    'pragma': 'no-cache',
    'priority': 'u=0, i',
    'referer': 'https://accounts.douban.com/',
    'sec-ch-ua': '"Google Chrome";v="135", "Not-A.Brand";v="8", "Chromium";v="135"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-site',
    'sec-fetch-user': '?1',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0.0.0 Safari/537.36'
}

cookies = {
    'bid': 'BicnGaTODSc',
    'll': '"118318"',
    '_vwo_uuid_v2': 'DEFFC7408C0D0FF7593040AC4E61FAD64|ac2613ed56fb53ef1acbecb84f610348',
    '__utmv': '30149280.28787',
    '__yadk_uid': 'wCr3fI3BV1pzk0VFtMq2z7jqFLzlDMeb',
    '_pk_id.100001.3ac3': 'f96df6db2e3310e5.1743257306.',
    'dbcl2': '"287874336:E4zFPH9M/ZM"',
    'ck': 'Ssqk',
    '__utmc': '30149280',
    '__utmc': '81379588',
    'push_doumail_num': '0',
    'push_noty_num': '0',
    '6333762c95037d16': 'CzuarIFmXLOForia%2BvE6UaOcQxK7SARy1Fzeroh22Bz%2FPngpuwRjyDRh9Rzxx9FnrbpglaW4GL3C0sZxk%2BqQjmdYzZXX7ASKtgYZPDxFK9YOcdIkMBYuCnuDXBCWC%2B1li%2BZEoVtHgX8kjrWrtaq6tt4X1zn5Fr%2FhoW2nJJIUwj5mRYd7uQODejdAQDnatwMTHwH2iqWi3eDOW%2BPvgb5aEevmd4WXFBIoIOfDXDvLAjTWa%2F7XidnTfchtjBHn1EMh7vL6E23tQxiWGGC38tbPIlYRboQEzJ0%2B2KTSNP6z97D%2B%2BYqvIM8ayg%3D%3D',
    '_TDID_CK': '1746258765517',
    '_pk_ref.100001.3ac3': '%5B%22%22%2C%22%22%2C1746267269%2C%22https%3A%2F%2Faccounts.douban.com%2F%22%5D',
    '_pk_ses.100001.3ac3': '1',
    '__utma': '30149280.1157961671.1742438035.1746258764.1746267269.14',
    '__utmz': '30149280.1746267269.14.5.utmcsr=accounts.douban.com|utmccn=(referral)|utmcmd=referral|utmcct=/',
    '__utmt_douban': '1',
    '__utma': '81379588.273910430.1743257305.1746258764.1746267269.7',
    '__utmz': '81379588.1746267269.7.4.utmcsr=accounts.douban.com|utmccn=(referral)|utmcmd=referral|utmcct=/',
    '__utmt': '1',
    '__utmb': '30149280.2.10.1746267269',
    '__utmb': '81379588.2.10.1746267269'
}
# 目标URL
base_url = "https://book.douban.com/latest"


def get_book_comments(book_url, max_pages=4):
    """获取单本书的所有有效评论（分页处理）"""
    comments_url = urljoin(book_url, "comments")
    logger.info(f"书籍的分页评论URL: {comments_url}")
    all_comments = []

    for page in range(1, max_pages + 1):
        try:
            # 构建分页URL
            page_url = f"{comments_url}?start={(page-1)*20}"
            response = requests.get(page_url, headers=headers, cookies=cookies)
            response.raise_for_status()
            response.encoding = "utf-8"

            soup = BeautifulSoup(response.text, "html.parser")
            comments_items = soup.find_all("div", class_="comment")

            # 如果当前页没有评论，终止分页
            if not comments_items:
                break

            for comment in comments_items:
                tag=comment.find('span',class_='comment-info')
                reviewer = tag.find('a').get_text(strip=True)

                # 先爬出short-content,如果没有完整的评论,就用这个short-content
                content = comment.find("span", class_="short").get_text(
                    strip=True
                )

                all_comments.append(
                    {
                        "reviewer": reviewer,
                        "content": content,
                    }
                )
                # 打印评论信息
                logger.info(f"      评论者: {reviewer}")
                logger.info(f"      内容: {content[:50]}")  # 输出 full_content 的前 50 个字符

            time.sleep(random.uniform(1, 3))  # 随机延迟

        except Exception as e:
            logger.error(f"获取评论页失败: {page_url}, 错误: {e}")
            break

    return all_comments


def get_book_info(url):
    try:
        response = requests.get(url, headers=headers, cookies=cookies)
        response.raise_for_status()
        response.encoding = "utf-8"
        soup = BeautifulSoup(response.text, "html.parser")
        books = soup.find_all("li", class_="media clearfix")

        book_list = []
        for book in books:
            h2_tag = book.find("h2")
            title = h2_tag.find('a',class_='fleft').get_text(strip=True)
            link = h2_tag.a["href"] if h2_tag.a else None

            if not link:  # 如果没有链接，跳过本书
                continue
            book_id= link.split("/")[-2]  # 提取书籍ID
            # 获取书籍基本信息
            book_info = {
                "book_name": title,
                "book_id": book_id,
                "book_rating": (
                    book.find("span", class_="font-small fleft").get_text(strip=True)
                )
            }

            book_url=f"https://book.douban.com/subject/{book_id}"
            book_response = requests.get(book_url, headers=headers, cookies=cookies)
            book_response.raise_for_status()
            book_response.encoding = "utf-8"
            book_soup = BeautifulSoup(book_response.text, "html.parser")
            info= book_soup.find("div", id="info")
            elements = info.find_all("span", class_="pl")
            for element in elements:
                name= element.get_text(strip=True)
                # print(name)
                if name == "作者":
                    text= element.next_sibling.next_sibling.text.strip()
                    book_info[name]=text
                elif name == "出版社:" or name == "出版年:" or name == "页数:":
                    name=name.replace(":","")
                    text= element.next_sibling.text.strip()
                    book_info[name]=text
            logger.info("-" * 80)
            logger.info(f"开始解析书籍: {title} link:{link}")

            # 获取书籍评论
            book_info["comment_list"] = get_book_comments(link,4)
            book_list.append(book_info)


        return book_list

    except Exception as e:
        logger.error(f"获取书籍信息失败: {e}")
        return None


def crawl_multiple_pages(start_page, end_page):

    for page in range(start_page, end_page + 1):
        url = f"{base_url}?p={page}"
        print(f"正在爬取第 {page} 页: {url}")

        books = get_book_info(url)
        page_books_data.extend(books)
    if page_books_data:
        save_to_json(page_books_data, "./output/books.json")


if __name__ == "__main__":
    # 禁用压缩,不然爬回来的数据是压缩格式显示为乱码
    headers["Accept-Encoding"] = "identity"
    page_books_data = []
    books = crawl_multiple_pages(1, 5)
