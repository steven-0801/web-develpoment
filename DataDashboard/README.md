# 电商数据看板

基于 Streamlit 构建的交互式数据看板，使用 **Kaggle 巴西电商真实数据集**（10万+ 订单记录）。

## 功能特性

- 📂 支持 CSV / Excel 文件上传
- 📊 自动生成柱状图、饼图、趋势图、分布图
- 🔧 交互式筛选（日期范围、多分类选择）
- 📈 数值统计（均值、标准差、分位数）
- 💾 导出筛选后的数据为 CSV
- 📦 真实数据集示例

## 真实数据来源

使用 Kaggle 公开数据集：**Brazilian E-Commerce Public Dataset**

- 10万+ 真实订单记录
- 包含商品价格、评分、数量、客户地理位置等
- 免费、无版权限制

## 快速开始

### 1. 下载真实数据

访问 [Kaggle 数据集页面](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) 下载 `olist_orders_dataset.csv`

### 2. 安装依赖

```bash
pip install -r requirements.txt
3. 运行应用
bash
streamlit run dashboard.py
项目结构
text
DataDashboard/
├── dashboard.py              # 主应用
├── requirements.txt          # 依赖列表
├── README.md
├── data/                     # 放置下载的数据集
│   └── olist_orders_dataset.csv
└── screenshots/              # 截图文件夹
与 Power BI/Tableau 的对比
本项目实现的是一个轻量级、开源的数据看板，适合：

快速数据探索

嵌入到其他应用

自定义修改代码

后续扩展
添加更多图表类型（散点图、箱线图）

集成数据库（SQLite/PostgreSQL）

添加用户认证

Docker 部署

License
MIT