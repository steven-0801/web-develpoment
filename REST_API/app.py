"""
REST API Service - Product Management
提供商品数据的 CRUD 操作接口
支持 JSON 数据、文件上传、数据导出
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import json
import os
import pandas as pd
from datetime import datetime
from functools import wraps
import uuid

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# ============================================================
# 加载配置
# ============================================================
def load_config():
    with open('config.json', 'r', encoding='utf-8') as f:
        return json.load(f)

CONFIG = load_config()

# 确保必要的文件夹存在
os.makedirs('data', exist_ok=True)
os.makedirs(CONFIG['upload_folder'], exist_ok=True)

# 数据文件路径
DATA_FILE = CONFIG['data_file']


# ============================================================
# 数据操作辅助函数
# ============================================================
def load_data():
    """从 JSON 文件加载数据"""
    if not os.path.exists(DATA_FILE):
        # 初始化示例数据
        sample_data = {
            "products": [
                {
                    "id": "1",
                    "name": "Laptop",
                    "price": 999.99,
                    "category": "Electronics",
                    "stock": 50,
                    "created_at": datetime.now().isoformat()
                },
                {
                    "id": "2",
                    "name": "Mouse",
                    "price": 25.99,
                    "category": "Electronics",
                    "stock": 200,
                    "created_at": datetime.now().isoformat()
                },
                {
                    "id": "3",
                    "name": "Desk Chair",
                    "price": 199.99,
                    "category": "Furniture",
                    "stock": 30,
                    "created_at": datetime.now().isoformat()
                }
            ]
        }
        save_data(sample_data)
        return sample_data
    
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_data(data):
    """保存数据到 JSON 文件"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_next_id(data):
    """生成下一个 ID"""
    ids = [int(p['id']) for p in data['products'] if p['id'].isdigit()]
    return str(max(ids) + 1) if ids else "1"


# ============================================================
# API 端点
# ============================================================

@app.route('/', methods=['GET'])
def home():
    """API 根路径 - 返回服务信息"""
    return jsonify({
        "title": CONFIG['api_title'],
        "version": CONFIG['api_version'],
        "status": "running",
        "endpoints": {
            "GET /api/products": "Get all products",
            "GET /api/products/<id>": "Get product by ID",
            "POST /api/products": "Create new product",
            "PUT /api/products/<id>": "Update product",
            "DELETE /api/products/<id>": "Delete product",
            "GET /api/products/search?q=keyword": "Search products",
            "GET /api/products/export/csv": "Export all products to CSV",
            "POST /api/products/upload": "Upload CSV to import products",
            "GET /api/stats": "Get API statistics"
        }
    })


@app.route('/api/products', methods=['GET'])
def get_products():
    """
    获取所有商品
    支持查询参数:
    - category: 按分类筛选
    - min_price: 最低价格
    - max_price: 最高价格
    - limit: 返回数量限制
    """
    data = load_data()
    products = data['products']
    
    # 获取查询参数
    category = request.args.get('category')
    min_price = request.args.get('min_price')
    max_price = request.args.get('max_price')
    limit = request.args.get('limit')
    
    # 筛选逻辑
    if category:
        products = [p for p in products if p['category'].lower() == category.lower()]
    
    if min_price:
        products = [p for p in products if p['price'] >= float(min_price)]
    
    if max_price:
        products = [p for p in products if p['price'] <= float(max_price)]
    
    if limit:
        products = products[:int(limit)]
    
    return jsonify({
        "success": True,
        "count": len(products),
        "data": products
    })


@app.route('/api/products/<product_id>', methods=['GET'])
def get_product(product_id):
    """获取单个商品"""
    data = load_data()
    product = next((p for p in data['products'] if p['id'] == product_id), None)
    
    if product:
        return jsonify({"success": True, "data": product})
    else:
        return jsonify({"success": False, "error": "Product not found"}), 404


@app.route('/api/products', methods=['POST'])
def create_product():
    """创建新商品"""
    if not request.is_json:
        return jsonify({"success": False, "error": "Content-Type must be application/json"}), 400
    
    new_product = request.get_json()
    
    # 验证必要字段
    required_fields = ['name', 'price']
    for field in required_fields:
        if field not in new_product:
            return jsonify({"success": False, "error": f"Missing field: {field}"}), 400
    
    data = load_data()
    
    # 生成 ID 和时间戳
    new_product['id'] = get_next_id(data)
    new_product['created_at'] = datetime.now().isoformat()
    
    # 设置默认值
    new_product.setdefault('category', 'Uncategorized')
    new_product.setdefault('stock', 0)
    
    data['products'].append(new_product)
    save_data(data)
    
    return jsonify({
        "success": True,
        "message": "Product created",
        "data": new_product
    }), 201


@app.route('/api/products/<product_id>', methods=['PUT'])
def update_product(product_id):
    """更新商品"""
    if not request.is_json:
        return jsonify({"success": False, "error": "Content-Type must be application/json"}), 400
    
    data = load_data()
    product = next((p for p in data['products'] if p['id'] == product_id), None)
    
    if not product:
        return jsonify({"success": False, "error": "Product not found"}), 404
    
    updates = request.get_json()
    
    # 更新字段（不允许修改 id 和 created_at）
    allowed_fields = ['name', 'price', 'category', 'stock']
    for field in allowed_fields:
        if field in updates:
            product[field] = updates[field]
    
    product['updated_at'] = datetime.now().isoformat()
    
    save_data(data)
    
    return jsonify({
        "success": True,
        "message": "Product updated",
        "data": product
    })


@app.route('/api/products/<product_id>', methods=['DELETE'])
def delete_product(product_id):
    """删除商品"""
    data = load_data()
    product = next((p for p in data['products'] if p['id'] == product_id), None)
    
    if not product:
        return jsonify({"success": False, "error": "Product not found"}), 404
    
    data['products'] = [p for p in data['products'] if p['id'] != product_id]
    save_data(data)
    
    return jsonify({
        "success": True,
        "message": "Product deleted"
    })


@app.route('/api/products/search', methods=['GET'])
def search_products():
    """搜索商品（按名称）"""
    keyword = request.args.get('q', '').lower()
    
    if not keyword:
        return jsonify({"success": False, "error": "Missing search keyword 'q'"}), 400
    
    data = load_data()
    results = [p for p in data['products'] if keyword in p['name'].lower()]
    
    return jsonify({
        "success": True,
        "count": len(results),
        "keyword": keyword,
        "data": results
    })


@app.route('/api/products/export/csv', methods=['GET'])
def export_to_csv():
    """导出所有商品到 CSV 文件"""
    data = load_data()
    products = data['products']
    
    if not products:
        return jsonify({"success": False, "error": "No data to export"}), 404
    
    # 转换为 DataFrame
    df = pd.DataFrame(products)
    
    # 生成文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"products_export_{timestamp}.csv"
    filepath = os.path.join(CONFIG['upload_folder'], filename)
    
    # 保存 CSV
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    
    return send_file(
        filepath,
        as_attachment=True,
        download_name=filename,
        mimetype='text/csv'
    )


@app.route('/api/products/upload', methods=['POST'])
def upload_csv():
    """上传 CSV 文件批量导入商品"""
    if 'file' not in request.files:
        return jsonify({"success": False, "error": "No file provided"}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({"success": False, "error": "No file selected"}), 400
    
    if not file.filename.endswith('.csv'):
        return jsonify({"success": False, "error": "Only CSV files are allowed"}), 400
    
    try:
        # 读取 CSV
        df = pd.read_csv(file)
        
        # 验证必要列
        required_columns = ['name', 'price']
        for col in required_columns:
            if col not in df.columns:
                return jsonify({
                    "success": False,
                    "error": f"CSV missing required column: {col}"
                }), 400
        
        data = load_data()
        imported_count = 0
        
        for _, row in df.iterrows():
            new_product = {
                "id": get_next_id(data),
                "name": row['name'],
                "price": float(row['price']),
                "category": row.get('category', 'Uncategorized'),
                "stock": int(row.get('stock', 0)) if pd.notna(row.get('stock')) else 0,
                "created_at": datetime.now().isoformat()
            }
            data['products'].append(new_product)
            imported_count += 1
        
        save_data(data)
        
        return jsonify({
            "success": True,
            "message": f"Imported {imported_count} products",
            "count": imported_count
        })
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """获取 API 统计信息"""
    data = load_data()
    products = data['products']
    
    # 计算统计信息
    categories = {}
    for p in products:
        cat = p.get('category', 'Uncategorized')
        categories[cat] = categories.get(cat, 0) + 1
    
    total_value = sum(p['price'] * p.get('stock', 0) for p in products)
    
    return jsonify({
        "success": True,
        "stats": {
            "total_products": len(products),
            "total_categories": len(categories),
            "categories": categories,
            "average_price": round(sum(p['price'] for p in products) / len(products), 2) if products else 0,
            "total_inventory_value": round(total_value, 2)
        }
    })


# ============================================================
# 启动应用
# ============================================================
if __name__ == '__main__':
    print("=" * 50)
    print(f"🚀 {CONFIG['api_title']} v{CONFIG['api_version']}")
    print("=" * 50)
    print(f"📍 运行地址: http://{CONFIG['host']}:{CONFIG['port']}")
    print(f"📖 API 文档: http://{CONFIG['host']}:{CONFIG['port']}/")
    print("=" * 50)
    
    app.run(
        host=CONFIG['host'],
        port=CONFIG['port'],
        debug=CONFIG['debug']
    )