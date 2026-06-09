# arxiv-mcp

MCP server for arxiv paper search and retrieval.

## 安装

```bash
pip install fastmcp arxiv pytest
```

## Claude Code 配置

在 Claude Code 的 MCP 配置中添加：

```json
{
  "mcpServers": {
    "arxiv": {
      "command": "python",
      "args": ["tools/arxiv-mcp/server.py"]
    }
  }
}
```

**不需要 API key** — arxiv API 完全开放。

## 工具

### search_arxiv

搜索 arxiv 论文。

| 参数 | 类型 | 默认 | 说明 |
|------|------|------|------|
| `query` | string | (必须) | 搜索关键词 |
| `max_results` | int | 20 | 最大返回数，上限 200 |

### get_paper

获取指定论文完整元数据。

| 参数 | 类型 | 说明 |
|------|------|------|
| `paper_id` | string | arxiv 论文 ID（如 "2301.07010"） |

## 测试

```bash
pytest test_server.py -v           # 单元测试 + 冒烟
pytest test_server.py -v -m slow   # 集成测试（真实 API，耗时较长）
```
