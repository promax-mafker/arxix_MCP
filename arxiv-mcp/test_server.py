"""Tests for arxiv-mcp server."""
from unittest.mock import MagicMock, patch
import pytest
from server import search_arxiv, get_paper


class TestSearchArxiv:
    """Unit tests for search_arxiv tool."""

    def test_returns_papers_list_on_success(self):
        """search_arxiv 正常返回时包含 papers 列表和 total 计数."""
        mock_paper = MagicMock()
        mock_paper.get_short_id.return_value = "2301.07010"
        mock_paper.title = "Test Paper"
        mock_paper.authors = [MagicMock(name="Author One")]
        mock_paper.published.year = 2023
        mock_paper.summary = "This is a test abstract."
        mock_paper.pdf_url = "https://arxiv.org/pdf/2301.07010"

        mock_client = MagicMock()
        mock_client.results.return_value = [mock_paper]

        with patch("server.arxiv.Client", return_value=mock_client):
            result = search_arxiv(query="test", max_results=5)

        assert "papers" in result
        assert isinstance(result["papers"], list)
        assert len(result["papers"]) == 1
        paper = result["papers"][0]
        assert paper["id"] == "2301.07010"
        assert paper["title"] == "Test Paper"
        assert "authors" in paper
        assert "year" in paper
        assert "summary" in paper
        assert "url" in paper

    def test_returns_empty_on_no_results(self):
        """search_arxiv 无结果时返回空列表."""
        mock_client = MagicMock()
        mock_client.results.return_value = []

        with patch("server.arxiv.Client", return_value=mock_client):
            result = search_arxiv(query="zxcvbnmasdfghjkl", max_results=5)

        assert result["papers"] == []
        assert result["total"] == 0

    def test_returns_error_on_api_failure(self):
        """search_arxiv API 异常时返回 error 字段."""
        mock_client = MagicMock()
        mock_client.results.side_effect = Exception("Connection refused")

        with patch("server.arxiv.Client", return_value=mock_client):
            result = search_arxiv(query="test", max_results=5)

        assert "error" in result
        assert "访问失败" in result["error"] or "arxiv" in result["error"].lower()


class TestGetPaper:
    """Unit tests for get_paper tool."""

    def test_returns_paper_metadata_on_success(self):
        """get_paper 正常返回时包含完整元数据."""
        mock_paper = MagicMock()
        mock_paper.get_short_id.return_value = "2301.07010"
        mock_paper.title = "Deep Learning Paper"
        mock_paper.authors = [MagicMock(), MagicMock()]
        mock_paper.published.year = 2024
        mock_paper.summary = "A groundbreaking paper."
        mock_paper.pdf_url = "https://arxiv.org/pdf/2301.07010"
        mock_paper.primary_category = "cs.LG"
        mock_paper.categories = ["cs.LG", "stat.ML"]
        mock_paper.comment = "Published at NeurIPS 2024"
        mock_paper.journal_ref = "NeurIPS 2024"
        mock_paper.doi = "10.1234/example"

        mock_client = MagicMock()
        mock_client.results.return_value = iter([mock_paper])

        with patch("server.arxiv.Client", return_value=mock_client):
            result = get_paper(paper_id="2301.07010")

        assert "error" not in result
        assert result["id"] == "2301.07010"
        assert result["title"] == "Deep Learning Paper"
        assert len(result["authors"]) == 2
        assert result["year"] == 2024
        assert result["summary"] == "A groundbreaking paper."
        assert result["primary_category"] == "cs.LG"
        assert result["categories"] == ["cs.LG", "stat.ML"]
        assert result["comment"] == "Published at NeurIPS 2024"
        assert result["journal_ref"] == "NeurIPS 2024"
        assert result["doi"] == "10.1234/example"

    def test_returns_error_for_nonexistent_paper(self):
        """get_paper 对不存在的 paper_id 返回 error."""
        mock_client = MagicMock()
        mock_client.results.side_effect = Exception("Paper not found")

        with patch("server.arxiv.Client", return_value=mock_client):
            result = get_paper(paper_id="nonexistent-99999")

        assert "error" in result
        assert "未找到" in result["error"]


@pytest.mark.slow
class TestIntegration:
    """Integration tests — hit real arxiv API."""

    def test_search_real_arxiv(self):
        """真实搜索应返回非空结果."""
        from server import search_arxiv
        result = search_arxiv(query="machine learning", max_results=3)
        assert "error" not in result, f"Unexpected error: {result.get('error')}"
        assert len(result["papers"]) > 0, "Expected at least 1 paper"
        paper = result["papers"][0]
        assert paper["id"]
        assert paper["title"]
        assert paper["summary"]
        assert paper["url"]

    def test_get_paper_real_arxiv(self):
        """真实获取指定论文应返回完整元数据."""
        from server import get_paper
        result = get_paper(paper_id="2301.07010")
        assert "error" not in result, f"Unexpected error: {result.get('error')}"
        assert result["title"]
        assert result["authors"]
        assert result["summary"]


def test_server_can_import():
    """冒烟测试：server.py 可以导入且 mcp 实例和两个工具存在."""
    import server
    assert hasattr(server, "mcp")
    assert hasattr(server, "search_arxiv")
    assert hasattr(server, "get_paper")
