import httpx
import pytest

from scripts.fetch_corpus import fetch_manifest_page


@pytest.mark.parametrize("status", [404, 410, 403])
def test_uses_pinned_archive_only_when_original_is_missing(status):
    original = "https://example.test/original"
    archive = "https://example.test/archived"
    calls = []

    def respond(request):
        calls.append(str(request.url))
        if str(request.url) == original:
            return httpx.Response(status)
        return httpx.Response(200, text="<title>Archived fixture</title>" + "Sample text. " * 40)

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        source = {"url": original, "archive_url": archive, "archive_date": "2024-12-27"}
        if status == 403:
            with pytest.raises(httpx.HTTPStatusError):
                fetch_manifest_page(client, source)
            assert calls == [original]
        else:
            result = fetch_manifest_page(client, source)
            assert calls == [original, archive]
            assert result["metadata"]["archive_url"] == archive
            assert result["metadata"]["original_url"] == original
            assert result["metadata"]["archive_date"] == "2024-12-27"
