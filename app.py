import streamlit as st
from openai import OpenAI

# 1. 页面配置
st.set_page_config(page_title="AI智能复盘教练", page_icon="🎯")
st.title("🎯 AI智能复盘教练")
st.caption("基于 GRAI 复盘法的专业引导助手")

# 2. 获取 API Key (从云端配置获取，为了安全)
# 如果你在本地运行，它会尝试读取 secrets，如果读不到会报错，稍后教你配置
try:
    api_key = st.secrets["DEEPSEEK_API_KEY"]
    base_url = "https://api.siliconflow.cn/v1" # 或者 deepseek 官方地址
    model_name = "deepseek-ai/DeepSeek-R1-Distill-Qwen-32B" # 你的模型名字
except:
    st.error("请配置 API Key")
    st.stop()

client = OpenAI(api_key=api_key, base_url=base_url)

# 3. 初始化对话历史
if "messages" not in st.session_state:
    st.session_state.messages = []
    # 欢迎语
    welcome_msg = "你好！我是你的复盘教练。我们会使用经典的复盘四步法：回顾目标、评估结果、分析原因、总结经验来引导你进行复盘。现在，请告诉我你想要复盘的事件最初的目标是什么？"
    st.session_state.messages.append({"role": "assistant", "content": welcome_msg})

# 4. 显示历史消息
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 5. 处理用户输入
if prompt := st.chat_input("输入你的想法..."):
    # 显示用户的话
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # AI 思考并回复
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        # 定义 System Prompt
        system_prompt = """
        你是一位拥有 15 年经验的资深敏捷教练。你的核心能力是使用 **GRAI 复盘法** (Goal-Result-Analysis-Insight) 引导用户进行深度反思。
        1. **Goal**: 询问目标。
        2. **Result**: 询问结果与差距。
        3. **Analysis**: 追问原因 (5 Whys)。
        4. **Insight**: 总结规律与行动计划。
        每次只问一个问题。
        """

        # 构造请求
        messages = [{"role": "system", "content": system_prompt}] + [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages
        ]

        try:
            stream = client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=0.7,
                stream=True # 开启流式输出，像打字机一样
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    full_response += chunk.choices[0].delta.content
                    message_placeholder.markdown(full_response + "▌")
            
            message_placeholder.markdown(full_response)
        except Exception as e:
            st.error(f"出错了: {e}")

    st.session_state.messages.append({"role": "assistant", "content": full_response})

# 添加清空按钮
if st.sidebar.button("🔄 开始新复盘"):
    st.session_state.messages = []
    st.rerun()