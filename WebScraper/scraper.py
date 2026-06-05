"""
豆瓣电影 Top 250 爬虫
支持配置文件 (config.json) - 用户可自定义URL、选择器、延迟等
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import json
import os
from datetime import datetime


def load_config(config_path="config.json"):
    """
    加载配置文件
    如果文件不存在，提示用户创建
    """
    if not os.path.exists(config_path):
        print(f"❌ 配置文件 '{config_path}' 不存在！")
        print("\n请创建 config.json 文件，参考以下格式：")
        print("""
{
    "base_url": "https://movie.douban.com/top250",
    "start_param": "start",
    "pages": 10,
    "items_per_page": 25,
    "request_delay": {"min": 1, "max": 3},
    "output": {
        "folder": "output",
        "filename_prefix": "douban_top250",
        "encoding": "utf-8-sig"
    },
    "headers": {
        "User-Agent": "Mozilla/5.0 ...",
        "Accept": "text/html,...",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Referer": "https://movie.douban.com/"
    },
    "selectors": {
        "movie_item": "div.item",
        "rank": "em",
        "title": "span.title",
        "original_title": "span.other",
        "info": "p",
        "rating": "span.rating_num",
        "votes": "div.star span:last-child",
        "quote": "span.inq",
        "detail_url": "a"
    }
}
        """)
        return None
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    print(f"✅ 已加载配置文件: {config_path}")
    return config


def build_url(config, page):
    """
    根据配置构建分页URL
    """
    base_url = config.get("base_url", "https://movie.douban.com/top250")
    start_param = config.get("start_param", "start")
    items_per_page = config.get("items_per_page", 25)
    start = page * items_per_page
    
    return f"{base_url}?{start_param}={start}"

def get_movie_list(config, page):
    """
    获取单页电影列表
    使用配置文件中的选择器
    每次请求前自动延迟
    """
    url = build_url(config, page)
    headers = config.get("headers", {})
    selectors = config.get("selectors", {})
    
    # 获取延迟配置
    delay_config = config.get("request_delay", {"min": 1, "max": 3})
    delay_min = delay_config.get("min", 1)
    delay_max = delay_config.get("max", 3)
    
    # 请求前随机延迟
    delay = random.uniform(delay_min, delay_max)
    print(f"  ⏳ 请求前等待 {delay:.1f} 秒...")
    time.sleep(delay)
    
    # 如果没有自定义headers，使用默认
    if not headers:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        response.encoding = 'utf-8'
    except requests.RequestException as e:
        print(f"  请求失败: {e}")
        return []
    
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 使用配置的选择器
    movie_selector = selectors.get("movie_item", "div.item")
    movie_items = soup.select(movie_selector)
    
    movies = []
    for item in movie_items:
        movie_data = {}
        
        # 排名
        rank_selector = selectors.get("rank", "em")
        rank_elem = item.select_one(rank_selector)
        movie_data['rank'] = rank_elem.get_text(strip=True) if rank_elem else ''
        
        # 中文标题
        title_selector = selectors.get("title", "span.title")
        title_elem = item.select_one(title_selector)
        movie_data['title'] = title_elem.get_text(strip=True) if title_elem else ''
        
        # 原名/其他标题
        original_selector = selectors.get("original_title", "span.other")
        original_elem = item.select_one(original_selector)
        if original_elem:
            original = original_elem.get_text(strip=True).replace('\xa0', '').replace('/', '').strip()
            movie_data['original_title'] = original
        else:
            movie_data['original_title'] = ''
        
        # 信息行（导演、年份等）
        info_selector = selectors.get("info", "p")
        info_elem = item.select_one(info_selector)
        if info_elem:
            info_text = info_elem.get_text(strip=True).replace('\xa0', ' ')
            # 简化的信息解析
            parts = info_text.split(' ')
            movie_data['director'] = ''
            movie_data['actors'] = ''
            movie_data['year'] = ''
            movie_data['country'] = ''
            movie_data['type'] = ''
            
            for part in parts:
                if '导演' in part:
                    movie_data['director'] = part
                elif '主演' in part:
                    movie_data['actors'] = part
                elif part and part[0].isdigit():
                    # 解析 年份/国家/类型
                    year_parts = part.split('/')
                    if len(year_parts) >= 1:
                        movie_data['year'] = year_parts[0].strip()
                    if len(year_parts) >= 2:
                        movie_data['country'] = year_parts[1].strip()
                    if len(year_parts) >= 3:
                        movie_data['type'] = year_parts[2].strip()
        else:
            movie_data['director'] = movie_data['actors'] = movie_data['year'] = ''
            movie_data['country'] = movie_data['type'] = ''
        
        # 评分
        rating_selector = selectors.get("rating", "span.rating_num")
        rating_elem = item.select_one(rating_selector)
        movie_data['rating'] = rating_elem.get_text(strip=True) if rating_elem else ''
        
        # 评价人数
        votes_selector = selectors.get("votes", "div.star span:last-child")
        votes_elem = item.select_one(votes_selector)
        votes_text = votes_elem.get_text(strip=True) if votes_elem else ''
        movie_data['votes'] = votes_text.replace('人评价', '') if votes_text else ''
        
        # 简介
        quote_selector = selectors.get("quote", "span.inq")
        quote_elem = item.select_one(quote_selector)
        movie_data['quote'] = quote_elem.get_text(strip=True) if quote_elem else ''
        
        # 详情链接
        url_selector = selectors.get("detail_url", "a")
        url_elem = item.select_one(url_selector)
        movie_data['detail_url'] = url_elem.get('href') if url_elem else ''
        
        # 爬取时间
        movie_data['scrape_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        movies.append(movie_data)
    
    return movies


def save_to_csv(config, movies):
    """
    保存数据到CSV
    """
    if not movies:
        print("没有数据可保存")
        return None
    
    output_config = config.get("output", {})
    output_folder = output_config.get("folder", "output")
    filename_prefix = output_config.get("filename_prefix", "scraped_data")
    encoding = output_config.get("encoding", "utf-8-sig")
    
    # 确保输出文件夹存在
    os.makedirs(output_folder, exist_ok=True)
    
    # 生成文件名（带时间戳）
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{output_folder}/{filename_prefix}_{timestamp}.csv"
    
    df = pd.DataFrame(movies)
    df.to_csv(filename, index=False, encoding=encoding)
    
    print(f"✅ 数据已保存到: {filename}")
    return filename


def print_summary(movies, config):
    """
    打印爬取摘要
    """
    if not movies:
        print("❌ 未获取到任何数据")
        return
    
    df = pd.DataFrame(movies)
    
    print("\n" + "=" * 50)
    print("📊 爬取摘要")
    print("=" * 50)
    print(f"总条数: {len(movies)}")
    
    # 如果有评分列，显示评分统计
    if 'rating' in df.columns:
        try:
            ratings = df['rating'].astype(float)
            print(f"平均评分: {ratings.mean():.2f}")
            print(f"最高评分: {ratings.max()}")
            print(f"最低评分: {ratings.min()}")
        except:
            pass
    
    print(f"\n数据预览（前5条）:")
    preview_cols = ['rank', 'title', 'rating', 'votes', 'quote']
    available_cols = [c for c in preview_cols if c in df.columns]
    print(df[available_cols].head().to_string())


def main():
    """
    主函数
    """
    print("=" * 50)
    print("🕷️  网页爬虫工具")
    print("=" * 50)
    
    # 加载配置
    config = load_config()
    if not config:
        return
    
    # 读取配置参数
    pages = config.get("pages", 10)
    delay_config = config.get("request_delay", {"min": 1, "max": 3})
    delay_min = delay_config.get("min", 1)
    delay_max = delay_config.get("max", 3)
    
    print(f"📋 配置信息:")
    print(f"  - 目标URL: {config.get('base_url', 'N/A')}")
    print(f"  - 总页数: {pages}")
    print(f"  - 每页数量: {config.get('items_per_page', 25)}")
    print(f"  - 请求延迟: {delay_min}-{delay_max} 秒")
    print()
    
    all_movies = []
    
    for page in range(pages):
        print(f"📄 正在爬取第 {page + 1}/{pages} 页...")
        
        movies = get_movie_list(config, page)
        all_movies.extend(movies)
        
        print(f"   本页获取 {len(movies)} 条，累计 {len(all_movies)} 条")
        
        # 随机延迟
        if page < pages - 1:
            delay = random.uniform(delay_min, delay_max)
            print(f"   ⏳ 等待 {delay:.1f} 秒...")
            time.sleep(delay)
    
    print(f"\n✅ 爬取完成！共获取 {len(all_movies)} 条数据")
    
    # 保存数据
    if all_movies:
        filename = save_to_csv(config, all_movies)
        print_summary(all_movies, config)
        
        print(f"\n💡 提示:")
        print(f"   - 如需修改爬取规则，编辑 config.json")
        print(f"   - 如需爬取其他网站，修改 base_url 和 selectors")
    else:
        print("\n❌ 爬取失败，请检查:")
        print("   1. 网络连接是否正常")
        print("   2. 目标网站是否可访问")
        print("   3. CSS选择器是否正确")


if __name__ == "__main__":
    main()