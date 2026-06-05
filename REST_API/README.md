# REST API Service - Product Management

一个生产就绪的 REST API 服务，提供完整的商品管理功能。支持 CRUD 操作、搜索筛选、CSV 导入导出、统计信息等。

## 功能特性

- ✅ 完整的 CRUD 操作（创建、读取、更新、删除）
- 🔍 搜索和筛选商品
- 📁 CSV 批量导入
- 📊 CSV 数据导出
- 📈 统计信息接口
- 🔄 跨域支持（CORS）
- ⚙️ JSON 配置文件
- 🇨🇳 原生中文支持

## 技术栈

| 技术 | 用途 |
|------|------|
| Flask | Web 框架 |
| Pandas | CSV 文件处理 |
| Flask-CORS | 跨域请求支持 |

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
2. 配置（可选）
编辑 config.json：

json
{
    "host": "0.0.0.0",
    "port": 5000,
    "debug": true,
    "data_file": "data/products.json",
    "upload_folder": "uploads",
    "api_title": "Product API Service",
    "api_version": "1.0.0"
}
3. 启动服务
bash
python app.py
看到以下输出表示成功：

text
==================================================
🚀 Product API Service v1.0.0
==================================================
📍 运行地址: http://0.0.0.0:5000
📖 API 文档: http://0.0.0.0:5000/
==================================================
 * Running on http://127.0.0.1:5000
4. 测试 API
打开新终端，运行：

bash
curl http://127.0.0.1:5000/
API 接口文档
基础信息
方法	端点	描述
GET	/	API 文档和状态
商品管理
方法	端点	描述
GET	/api/products	获取所有商品（支持筛选）
GET	/api/products/<id>	获取单个商品
POST	/api/products	创建新商品
PUT	/api/products/<id>	更新商品
DELETE	/api/products/<id>	删除商品
GET	/api/products/search?q=	搜索商品
GET	/api/products/export/csv	导出 CSV
POST	/api/products/upload	导入 CSV
GET	/api/stats	获取统计信息
查询参数
参数	说明	示例
category	按分类筛选	?category=电子产品
min_price	最低价格	?min_price=50
max_price	最高价格	?max_price=500
limit	返回数量限制	?limit=10
使用示例
获取所有商品
bash
curl http://127.0.0.1:5000/api/products
响应示例：

json
{
  "success": true,
  "count": 3,
  "data": [
    {
      "id": "1",
      "name": "Laptop",
      "price": 999.99,
      "category": "Electronics",
      "stock": 50,
      "created_at": "2025-05-17T10:30:00"
    }
  ]
}
获取单个商品
bash
curl http://127.0.0.1:5000/api/products/1
创建商品
bash
curl -X POST http://127.0.0.1:5000/api/products \
  -H "Content-Type: application/json" \
  -d '{"name":"机械键盘","price":299.99,"category":"电子产品","stock":50}'
响应示例：

json
{
  "success": true,
  "message": "Product created",
  "data": {
    "id": "4",
    "name": "机械键盘",
    "price": 299.99,
    "category": "电子产品",
    "stock": 50,
    "created_at": "2025-05-17T15:30:00"
  }
}
更新商品
bash
curl -X PUT http://127.0.0.1:5000/api/products/1 \
  -H "Content-Type: application/json" \
  -d '{"price":899.99}'
删除商品
bash
curl -X DELETE http://127.0.0.1:5000/api/products/3
搜索商品
bash
curl "http://127.0.0.1:5000/api/products/search?q=键盘"
按分类筛选
bash
curl "http://127.0.0.1:5000/api/products?category=电子产品"
价格范围筛选
bash
curl "http://127.0.0.1:5000/api/products?min_price=100&max_price=500"
导出 CSV
在浏览器中访问：

text
http://127.0.0.1:5000/api/products/export/csv
CSV 文件会自动下载。

导入 CSV
bash
curl -X POST http://127.0.0.1:5000/api/products/upload \
  -F "file=@products.csv"
CSV 文件格式要求：

列名	必填	说明
name	✅	商品名称
price	✅	商品价格
category	❌	分类（默认：Uncategorized）
stock	❌	库存（默认：0）
获取统计信息
bash
curl http://127.0.0.1:5000/api/stats
响应示例：

json
{
  "success": true,
  "stats": {
    "total_products": 5,
    "total_categories": 3,
    "categories": {
      "Electronics": 2,
      "Furniture": 1,
      "电子产品": 2
    },
    "average_price": 389.99,
    "total_inventory_value": 12500.50
  }
}
项目结构
text
REST_API/
├── app.py                # 主应用
├── config.json           # 配置文件
├── requirements.txt      # 依赖列表
├── README.md             # 项目说明
├── data/                 # 数据存储
│   └── products.json     # 商品数据
├── uploads/              # 上传文件临时目录
└── screenshots/          # 截图文件夹
    ├── terminal.png      # 终端运行截图
    ├── api_test.png      # API 测试截图
    └── csv_export.png    # CSV 导出截图
常见问题
Q: 端口被占用怎么办？
修改 config.json 中的 port 值，例如改为 5001。

Q: Mac 上 5000 端口被 AirPlay 占用？
关闭 AirPlay 接收器，或换用其他端口（推荐 5001）。

Q: 如何让其他设备访问？
确保 host 设置为 0.0.0.0，然后用本机 IP 访问：

text
http://192.168.x.x:5000
后续扩展方向
添加数据库支持（SQLite / PostgreSQL）

添加 JWT 身份认证

添加分页功能

添加 Docker 部署支持

添加 API 限流

License
MIT