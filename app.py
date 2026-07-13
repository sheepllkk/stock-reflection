import streamlit as st
import pandas as pd
import plotly.express as px

# 1. 设置网页标题和布局
st.set_page_config(page_title="老爸的专属交易复盘室", layout="wide")
st.title("📈 老爸的专属交易复盘室")
st.markdown("数据不会说谎，来看看你最近的真实战绩吧！")

# 2. 侧边栏：上传数据区域
st.sidebar.header("📂 第一步：上传账单")
st.sidebar.markdown("请在下方拖拽或选择券商导出的历史交割单 (CSV 格式)")
uploaded_file = st.sidebar.file_uploader("", type=["csv"])

# 3. 主界面逻辑
if uploaded_file is not None:
    # 文件传上来了，显示一个友好的提示，并给出按钮
    st.info("✅ 文件上传成功！点击下方按钮开始分析。")
    
    # 核心：生成一个按钮，只有点击了才会往下执行
    if st.button("🚀 马上开始无情复盘！", type="primary"):
        
        # 加上一个加载动画，显得程序很高级在拼命计算
        with st.spinner('正在疯狂疯狂计算胜率和盈亏...'):
            
            # --- 以下是数据处理核心 ---
            # 尝试读取数据（遇到编码问题自动处理）
            try:
                df = pd.read_csv(uploaded_file, encoding='utf-8')
            except UnicodeDecodeError:
                df = pd.read_csv(uploaded_file, encoding='gbk')
            
            # 【重要提示】：这里的 '盈亏金额' 和 '交易日期' 
            # 必须和你爸导出来的表格里的表头一模一样！如果不叫这个，请在代码里改掉。
            # 这里我们假设只要包含“盈亏金额”这一列且不为0的就是平仓记录
            if '盈亏金额' in df.columns:
                trades = df[df['盈亏金额'] != 0].copy()
                
                if not trades.empty:
                    # 计算核心指标
                    total_trades = len(trades)
                    winning_trades = len(trades[trades['盈亏金额'] > 0])
                    win_rate = (winning_trades / total_trades) * 100
                    total_profit = trades['盈亏金额'].sum()
                    
                    # 4. 展示战绩看板
                    st.header("📊 核心战绩看板")
                    col1, col2, col3 = st.columns(3)
                    col1.metric("总交易笔数", f"{total_trades} 笔")
                    col2.metric("真实胜率", f"{win_rate:.1f}%")
                    col3.metric("净盈亏总额", f"¥ {total_profit:.2f}", delta=float(total_profit))
                    
                    st.divider()
                    
                    # 5. 可视化图表
                    st.header("📉 盈亏分布情况")
                    fig = px.bar(trades, x='交易日期', y='盈亏金额', color='盈亏金额', 
                                 color_continuous_scale=px.colors.diverging.RdYlGn,
                                 title="单笔交易盈亏柱状图 (绿赚红亏)")
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # 6. 毒舌 AI 点评环节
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
                st.error("表格里找不到叫【盈亏金额】的列名哦！请打开CSV文件核对一下表头叫什么，然后修改代码。")

else:
    # 还没上传文件时的空状态提示
    st.write("👈 请先在左侧上传文件哦~")