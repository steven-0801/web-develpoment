# Web Scraper - Configurable Crawler

A flexible Python web scraper that reads configuration from JSON file. Users can customize target URL, CSS selectors, request delays, and output settings without touching the code.

## Features

- **Configurable** – All settings in `config.json`, no coding required
- **Request delay** – Random delays between requests to avoid being blocked
- **CSV export** – Saves scraped data to CSV (Excel-compatible)
- **Extensible** – Easy to adapt for different websites by changing selectors

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
2. Configure the scraper
Edit config.json to set:

Target URL

CSS selectors for the data you want

Request delay range

Output folder and filename

3. Run the scraper
bash
python scraper.py
4. Find your data
Output CSV files are saved in the output/ folder.

Configuration Reference
Setting	Description	Example
base_url	Target website URL	"https://movie.douban.com/top250"
pages	Number of pages to scrape	10
items_per_page	Items per page (for URL pagination)	25
request_delay.min	Minimum delay between requests (seconds)	1
request_delay.max	Maximum delay between requests (seconds)	3
selectors	CSS selectors for each data field	See example below
CSS Selectors Configuration
json
"selectors": {
    "movie_item": "div.item",
    "rank": "em",
    "title": "span.title",
    "rating": "span.rating_num",
    "quote": "span.inq"
}
To scrape a different website, inspect the target page and update these selectors.

Sample Output
csv
rank,title,rating,votes,quote
1,肖申克的救赎,9.7,3000000+,希望让人自由
2,霸王别姬,9.6,2000000+,风华绝代
3,这个杀手不太冷,9.4,2000000+,怪蜀黍和小萝莉
Output Preview
After running the scraper, you'll see:

text
==================================================
🕷️  网页爬虫工具
==================================================
✅ 已加载配置文件: config.json

📋 配置信息:
  - 目标URL: https://movie.douban.com/top250
  - 总页数: 10
  - 每页数量: 25
  - 请求延迟: 1.0-3.0 秒（每次请求前）


📄 正在爬取第 1/10 页...
  ⏳ 请求前等待 2.1 秒...
   ✅ 本页获取 25 条，累计 25 条

...

✅ 爬取完成！共获取 250 条数据
✅ 数据已保存到: output/douban_top250_20250517_150000.csv
Customizing for Other Websites
To scrape a different website:

Change base_url in config.json

Update selectors – Right-click on the target element in browser → Inspect → Copy selector

Adjust request_delay – Increase if the site has strict anti-scraping

Modify pagination – Change start_param and items_per_page if needed

Example: Scraping a News Site
json
{
    "base_url": "https://example-news.com/latest",
    "pages": 5,
    "items_per_page": 20,
    "selectors": {
        "movie_item": "article.news-item",
        "title": "h2.title",
        "quote": "p.summary"
    }
}
Tech Stack
requests – HTTP requests

BeautifulSoup4 – HTML parsing

pandas – Data export to CSV

json – Configuration loading

Use Cases
Price monitoring

News/article collection

Job listing aggregation

Real estate data scraping

Product catalog extraction

Notes
Always check robots.txt before scraping

Respect the target website's terms of service

Use reasonable delays to avoid overloading servers

Consider using proxies for large-scale scraping

License
MIT

text

---

## 截图建议

在 `screenshots/` 文件夹中添加：

| 文件名 | 内容 |
|--------|------|
| `config.png` | config.json 文件内容截图 |
| `terminal.png` | 终端运行输出 |
| `output.png` | 生成的 CSV 文件在 Excel 中打开的效果 |

---

## 文件结构
WebScraper/
├── config.json # 配置文件（用户可编辑）
├── scraper.py # 主脚本
├── requirements.txt # 依赖列表
├── README.md # 项目说明
├── output/ # 输出文件夹（自动创建）
│ └── douban_top250_*.csv
└── screenshots/ # 截图文件夹
├── config.png
├── terminal.png
└── output.png