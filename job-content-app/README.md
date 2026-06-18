# 摆渡计划内容生成工具

两个协作者共同运营求职类社媒账号的内容生成工具，网页端多人共享，风格配置统一管理。

## 功能

| 功能 | 说明 |
|---|---|
| 📋 投递信息整理 | 粘贴招聘文本/URL → 自动提取职位信息 → 生成美观表格 + 五步框架深度分析 |
| ✍️ 文章洗稿 | 粘贴多篇参考文章 → 融合成原创文章 → 支持无限迭代调整 |
| 🎨 风格设置 | 可视化调整人设/语气/平台调性，导出配置与协作者共享 |

## 技术栈

- **前端**：Streamlit
- **AI**：OpenAI 兼容接口（默认 KIMI，可切换 DeepSeek/通义千问等）
- **部署**：Streamlit Community Cloud（免费）

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API

复制 `.env.example` 为 `.env`，填入 API 配置：

```env
DEEPSEEK_API_KEY=你的API-Key
DEEPSEEK_BASE_URL=https://api.moonshot.cn/v1
EXTRACTION_MODEL=moonshot-v1-8k
ANALYSIS_MODEL=moonshot-v1-8k
REWRITE_MODEL=moonshot-v1-8k
```

### 3. 启动

```bash
streamlit run app.py
```

浏览器打开 `http://localhost:8501`。

## 部署到 Streamlit Cloud

1. 代码推送到 GitHub
2. 在 [share.streamlit.io](https://share.streamlit.io) 关联仓库，选择 `app.py`
3. 在 Settings → Secrets 粘贴共享配置
4. 获得公网地址，协作者浏览器即可访问

## 项目结构

```
job-content-app/
├── app.py                    # 主入口
├── config/
│   └── style_config.py       # 风格配置（三级体系：默认/Secrets/Session）
├── prompts/
│   ├── job_extraction.py     # 职位提取 + 五步框架分析 prompt
│   └── article_rewriting.py  # 文章洗稿 + 迭代调整 prompt
├── services/
│   └── llm_client.py         # LLM 调用封装（自动重试）
├── ui/
│   ├── sidebar.py            # 侧边栏：快速风格开关
│   ├── tab_jobs.py           # Tab 1：投递信息整理
│   ├── tab_rewrite.py        # Tab 2：文章洗稿
│   └── tab_settings.py       # Tab 3：风格设置
├── utils/
│   └── formatting.py         # Markdown 表格构建
├── .env.example              # 配置模板（可提交 Git）
├── .env                      # 实际配置（已 gitignore）
└── requirements.txt
```
