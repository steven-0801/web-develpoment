"""
数据看板 - Streamlit 版本
使用 Kaggle 巴西电商真实数据集
支持 CSV/Excel 上传，自动生成图表和统计
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json
import os

# ============================================================
# 页面配置
# ============================================================
st.set_page_config(
    page_title="电商数据看板",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# 加载配置
# ============================================================
def load_config():
    if os.path.exists("config.json"):
        with open("config.json", "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "app_title": "电商数据看板",
        "app_subtitle": "基于 Kaggle 巴西电商真实数据",
        "default_sample": "data/olist_orders_dataset.csv"
    }

CONFIG = load_config()

# ============================================================
# 侧边栏 - 数据加载
# ============================================================
st.sidebar.title("📂 数据加载")

# 数据源选择
data_source = st.sidebar.radio(
    "选择数据源",
    ["使用示例数据（Kaggle真实数据）", "上传自定义文件"]
)

df = None

if data_source == "使用示例数据（Kaggle真实数据）":
    sample_path = CONFIG.get("default_sample", "data/olist_orders_dataset.csv")
    if os.path.exists(sample_path):
        df = pd.read_csv(sample_path)
        st.sidebar.success(f"✅ 已加载 Kaggle 巴西电商数据: {len(df):,} 行")
    else:
        st.sidebar.error(f"请先下载数据集放到 {sample_path}")
        st.sidebar.info("下载地址: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce")
else:
    uploaded_file = st.sidebar.file_uploader(
        "上传 CSV 或 Excel 文件",
        type=["csv", "xlsx", "xls"]
    )
    if uploaded_file:
        try:
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)
            st.sidebar.success(f"✅ 已上传: {len(df):,} 行, {len(df.columns)} 列")
        except Exception as e:
            st.sidebar.error(f"文件读取失败: {e}")

# ============================================================
# 主界面
# ============================================================
st.title(f"📊 {CONFIG['app_title']}")
st.caption(CONFIG['app_subtitle'])

if df is None:
    st.info("👈 请从左侧选择数据源或上传文件")
    
    # 显示下载指引
    with st.expander("📖 如何获取真实数据？", expanded=True):
        st.markdown("""
        ### 推荐数据集：Kaggle 巴西电商公开数据集
        
        这是一个真实的巴西电商平台交易数据，包含：
        - **10万+** 订单记录
        - 商品价格、评分、数量
        - 客户地理位置
        - 付款方式和时间
        
        **下载步骤：**
        1. 访问 [Kaggle 数据集页面](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
        2. 注册/登录 Kaggle（免费）
        3. 下载 `olist_orders_dataset.csv`
        4. 创建 `data/` 文件夹，将文件放入其中
        
        **其他可用数据集：**
        - [Sales & Customer Insights](https://www.kaggle.com/datasets/ajinkyachintawar/sales-and-customer-behaviour-insights)
        - [US Sales Dataset](https://www.kaggle.com/datasets/rohitsahoo/sales-forecasting)
        """)
    st.stop()

# ============================================================
# 数据预处理（针对真实数据）
# ============================================================
# 如果存在 order_purchase_timestamp 列，转换为日期
if 'order_purchase_timestamp' in df.columns:
    df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'])
    df['order_date'] = df['order_purchase_timestamp'].dt.date
    df['order_month'] = df['order_purchase_timestamp'].dt.strftime('%Y-%m')

# 如果存在 price 列，确保是数值
if 'price' in df.columns:
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
if 'payment_value' in df.columns:
    df['payment_value'] = pd.to_numeric(df['payment_value'], errors='coerce')

# ============================================================
# 数据概览
# ============================================================
st.header("📋 数据概览")

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("总记录数", f"{len(df):,}")
with col2:
    st.metric("总列数", len(df.columns))
with col3:
    # 如果有价格列，显示总销售额
    price_col = None
    for col in ['price', 'payment_value', 'sales']:
        if col in df.columns:
            price_col = col
            break
    if price_col:
        total_sales = df[price_col].sum()
        st.metric("总销售额", f"¥{total_sales:,.0f}")
    else:
        st.metric("数值列数", len(df.select_dtypes(include=['number']).columns))
with col4:
    missing_count = df.isnull().sum().sum()
    st.metric("缺失值总数", f"{missing_count:,}")

# ============================================================
# 数据预览
# ============================================================
with st.expander("🔍 查看原始数据", expanded=False):
    st.dataframe(df.head(100), use_container_width=True)

# ============================================================
# 数据筛选
# ============================================================
st.header("🔧 数据筛选")

col1, col2 = st.columns(2)

with col1:
    # 日期列筛选（自动检测）
    date_cols = [c for c in df.columns if 'date' in c.lower() or 'timestamp' in c.lower() or '日期' in c]
    if date_cols:
        date_col = st.selectbox("按日期筛选", date_cols)
        try:
            df[date_col] = pd.to_datetime(df[date_col])
            min_date = df[date_col].min()
            max_date = df[date_col].max()
            date_range = st.date_input("日期范围", [min_date, max_date])
            if len(date_range) == 2:
                mask = (df[date_col].dt.date >= date_range[0]) & (df[date_col].dt.date <= date_range[1])
                df = df[mask]
        except:
            pass

with col2:
    # 分类列筛选
    category_cols = df.select_dtypes(include=['object']).columns.tolist()
    if category_cols:
        category_col = st.selectbox("按分类筛选", ["无"] + category_cols[:5])
        if category_col != "无":
            unique_values = df[category_col].dropna().unique()
            if len(unique_values) > 20:
                # 如果分类太多，使用多选框
                selected = st.multiselect(f"选择 {category_col}（共{len(unique_values)}种）", 
                                          unique_values, 
                                          default=unique_values[:5] if len(unique_values) > 5 else unique_values)
            else:
                selected = st.multiselect(f"选择 {category_col}", unique_values, default=unique_values)
            if selected:
                df = df[df[category_col].isin(selected)]

st.caption(f"📌 当前数据: {len(df):,} 行")

# ============================================================
# 图表分析
# ============================================================
st.header("📈 图表分析")

# 获取数值列和分类列
numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
category_cols = df.select_dtypes(include=['object']).columns.tolist()

# 过滤掉 ID 类列
category_cols = [c for c in category_cols if not c.endswith('_id') and not c.endswith('ID')]

if len(numeric_cols) > 0 and len(category_cols) > 0:
    tab1, tab2, tab3, tab4 = st.tabs(["📊 柱状图", "🥧 饼图", "📉 趋势图", "📦 数据分布"])
    
    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            x_col = st.selectbox("X 轴（分类）", category_cols, key="bar_x")
        with col2:
            y_col = st.selectbox("Y 轴（数值）", numeric_cols, key="bar_y")
        
        if x_col and y_col:
            # 聚合数据
            agg_df = df.groupby(x_col)[y_col].sum().reset_index().sort_values(y_col, ascending=False).head(15)
            fig = px.bar(agg_df, x=x_col, y=y_col, 
                        title=f"{y_col} TOP 15",
                        color=x_col,
                        text_auto='.0f')
            fig.update_layout(xaxis_title=x_col, yaxis_title=y_col)
            st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            pie_col = st.selectbox("分类列", category_cols, key="pie")
        with col2:
            value_col = st.selectbox("数值列（可选）", ["计数"] + numeric_cols, key="pie_value")
        
        if pie_col:
            if value_col == "计数":
                pie_df = df[pie_col].value_counts().reset_index()
                pie_df.columns = [pie_col, "数量"]
                fig = px.pie(pie_df, values="数量", names=pie_col, 
                            title=f"按 {pie_col} 分布（数量）")
            else:
                pie_df = df.groupby(pie_col)[value_col].sum().reset_index()
                fig = px.pie(pie_df, values=value_col, names=pie_col, 
                            title=f"{value_col} 按 {pie_col} 占比")
            st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        # 时间趋势图
        date_cols = [c for c in df.columns if 'date' in c.lower() or 'month' in c.lower()]
        if date_cols:
            date_col = st.selectbox("时间列", date_cols, key="trend")
            if date_col:
                try:
                    df[date_col] = pd.to_datetime(df[date_col])
                    # 按月份聚合
                    df['trend_month'] = df[date_col].dt.strftime('%Y-%m')
                    value_col = st.selectbox("数值列", numeric_cols, key="trend_value")
                    if value_col:
                        trend_df = df.groupby('trend_month')[value_col].sum().reset_index()
                        fig = px.line(trend_df, x='trend_month', y=value_col, 
                                     title=f"{value_col} 月度趋势")
                        fig.update_layout(xaxis_title="月份", yaxis_title=value_col)
                        st.plotly_chart(fig, use_container_width=True)
                except:
                    st.info("日期格式解析失败")
        else:
            st.info("没有找到日期列，无法生成趋势图")
    
    with tab4:
        # 数值列分布
        selected_num = st.selectbox("选择数值列查看分布", numeric_cols, key="dist")
        if selected_num:
            fig = px.histogram(df, x=selected_num, nbins=50,
                              title=f"{selected_num} 分布")
            fig.update_layout(xaxis_title=selected_num, yaxis_title="频次")
            st.plotly_chart(fig, use_container_width=True)
            
            # 显示统计摘要
            st.subheader("统计摘要")
            st.dataframe(df[selected_num].describe().to_frame().T, use_container_width=True)

# ============================================================
# 数值统计
# ============================================================
st.header("📐 数值统计")

if len(numeric_cols) > 0:
    selected_stats = st.multiselect("选择要分析的数值列", numeric_cols, default=numeric_cols[:3] if len(numeric_cols) > 3 else numeric_cols)
    
    if selected_stats:
        stats_df = df[selected_stats].describe().round(2)
        st.dataframe(stats_df, use_container_width=True)

# ============================================================
# 导出功能
# ============================================================
st.header("💾 导出数据")

col1, col2 = st.columns(2)

with col1:
    csv_data = df.to_csv(index=False).encode('utf-8-sig')
    st.download_button(
        label="📥 下载 CSV",
        data=csv_data,
        file_name=f"dashboard_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )

with col2:
    st.info("💡 提示: 图表可以右键保存为图片")

# ============================================================
# 页脚
# ============================================================
st.divider()
st.caption(f"📊 数据看板 | 数据来源: Kaggle 巴西电商数据集 | 更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")