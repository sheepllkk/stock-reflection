import streamlit as st
import pandas as pd
import plotly.express as px

# 1. 设置网页标题和布局
st.set_page_config(page_title="老爸的专属交易复盘室", layout="wide")
st.title("📈 老爸的专属交易复盘室")

# ================= 新增：程序简介 =================
st.info("""
**💡 简介：你的“无情”赛博交易教练** 这个工具不预测未来，只陈述事实。绝大多数交易者亏钱的原因在于**缺乏客观的复盘**——赚钱凭运气，亏钱死扛单。
本程序通过数据可视化的方式，帮你一秒算出**真实胜率**、**盈亏分布**，并找出潜意识里的交易坏习惯。  
*“少亏一笔情绪化的冤枉钱，就是最大的盈利。”*
""")
# ==================================================

# 2. 侧边栏：上传数据区域
st.sidebar.header("📂 第一步：上传账单")

# ================= 新增：操作指引 (折叠面板) =================
with st.sidebar.expander("❓ 不知道怎么导出数据？点击查看教程"):
    st.markdown("""
    **如何从券商软件导出交割单：**
    1. **登录电脑版**：打开你常用的电脑版炒股软件（如双子星、同花顺、东方财富等）。
    2. **找到交割单**：点击顶部的 `交易` 或按 `F4`，在左侧菜单寻找 **`历史成交`** 或 **`交割单`**（推荐交割单）。
    3. **设定时间**：在查询界面上方，把时间范围拉长，比如选择“最近半年”或“今年以来”，点击查询。
    4. **导出文件**：在显示出的表格数据上点击 **鼠标右键**，选择 **`导出数据`** 或 **`保存为Excel/CSV`**。
    5. **上传**：把刚才保存到桌面的文件，拖拽到下方区域即可！
    """)
# =========================================================

st.sidebar.markdown("请在下方拖拽或选择券商导出的历史交割单 (CSV 格式)")
uploaded_file = st.sidebar.file_uploader("", type=["csv"])

# 3. 主界面逻辑
if uploaded_file is not None:
    st.success("✅ 文件上传成功！点击下方按钮开始分析。")
    
    if st.button("🚀 马上开始无情复盘！", type="primary"):
        with st.spinner('正在疯狂计算胜率和盈亏...'):
            try:
                df = pd.read_csv(uploaded_file, encoding='utf-8')
            except UnicodeDecodeError:
                try:
                    df = pd.read_csv(uploaded_file, encoding='gbk')
                except:
                    st.error("读取失败！如果上传的是 Excel (.xls/.xlsx) 文件，请先另存为 CSV 格式再上传哦。")
                    st.stop()
            
            # 【注意核对这里的列名！】
            if '盈亏金额' in df.columns:
                trades = df[df['盈亏金额'] != 0].copy()
                
                if not trades.empty:
                    total_trades = len(trades)
                    winning_trades = len(trades[trades['盈亏金额'] > 0])
                    win_rate = (winning_trades / total_trades) * 100
                    total_profit = trades['盈亏金额'].sum()
                    
                    st.header("📊 核心战绩看板")
                    col1, col2, col3 = st.columns(3)
                    col1.metric("总交易笔数", f"{total_trades} 笔")
                    col2.metric("真实胜率", f"{win_rate:.1f}%")
                    col3.metric("净盈亏总额", f"¥ {total_profit:.2f}", delta=float(total_profit))
                    
                    st.divider()
                    
                    st.header("📉 盈亏分布情况")
                    fig = px.bar(trades, x='交易日期', y='盈亏金额', color='盈亏金额', 
                                 color_continuous_scale=px.colors.diverging.RdYlGn,
                                 title="单笔交易盈亏柱状图 (绿赚红亏)")
                    st.plotly_chart(fig, use_container_width=True)
                    
                    st.header("🤖 无情点评")
                    if win_rate < 50:
                        st.error(f"老爸，你这胜率只有 {win_rate:.1f}% 啊！抛硬币都比这准。说明你的买点有很大问题，别总想着抄底了，多看看趋势吧！")
                    elif total_profit < 0:
                        st.warning("虽然胜率还行，但总账是亏的！说明你每次赚钱就跑（赚小钱），一亏钱就死扛（亏大钱）。要严格止损啊！")
                    else:
                        st.success("这波操作不错，总账是赚的！继续保持这个节奏，管住手，不该交易的时候千万别乱动。")
                        
                else:
                    st.warning("这份数据里没有盈亏记录，是不是只导出了买入没有卖出？")
            else:
                st.error("表格里找不到叫【盈亏金额】的列名哦！请核对一下你们家软件导出来的表头到底叫什么名字。")
else:
    st.write("👈 准备好账单后，请在左侧上传文件开始吧！")
