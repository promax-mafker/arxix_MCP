"""
arxiv-mcp: MCP server for arxiv paper search and retrieval.
Tools: search_arxiv, get_paper
"""
import arxiv
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("arxiv-mcp")


def _format_author(author) -> str:
    """Format an arxiv author object to string."""
    return str(author)


@mcp.tool()
def search_arxiv(query: str, max_results: int = 20) -> dict:
    """搜索 arxiv 论文。

    Args:
        query: 搜索关键词，支持 arxiv 查询语法（如 ti:transformer, cat:cs.AI）
        max_results: 最大返回数量，默认20，上限200

    Returns:
        dict: {"papers": [...], "total": N} 或 {"error": "..."}
    """
    max_results = min(max_results, 200)

    try:
        client = arxiv.Client()
        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.Relevance,
        )
        papers = []
        for result in client.results(search):
            papers.append({
                "id": result.get_short_id(),
                "title": result.title,
                "authors": [_format_author(a) for a in result.authors],
                "year": result.published.year if result.published else None,
                "summary": result.summary,
                "url": result.pdf_url,
            })

        return {"papers": papers, "total": len(papers)}

    except Exception as e:
        return {"error": f"arxiv 访问失败: {str(e)}"}


@mcp.tool()
def get_paper(paper_id: str) -> dict:
    """获取指定论文的完整元数据。

    Args:
        paper_id: arxiv 论文 ID（如 "2301.07010"）

    Returns:
        dict: 论文完整元数据，或 {"error": "..."}
    """
    try:
        client = arxiv.Client()
        search = arxiv.Search(id_list=[paper_id])
        paper = next(client.results(search))

        return {
            "id": paper.get_short_id(),
            "title": paper.title,
            "authors": [_format_author(a) for a in paper.authors],
            "year": paper.published.year if paper.published else None,
            "summary": paper.summary,
            "url": paper.pdf_url,
            "primary_category": paper.primary_category,
            "categories": paper.categories,
            "comment": paper.comment,
            "journal_ref": paper.journal_ref,
            "doi": paper.doi,
        }

    except Exception as e:
        return {"error": f"论文 {paper_id} 未找到: {str(e)}"}


def main():
    """Entry point — start the MCP server."""
    mcp.run()

if __name__ == "__main__":
    main()
