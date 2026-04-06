import pytest
import httpx
from bot.services.ai_service import AIService


@pytest.mark.asyncio
async def test_ai_service_success_response(mocker):
    # Mock the AsyncClient.post response
    mock_response = mocker.Mock(spec=httpx.Response)
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "Hello user", "role": "assistant"}}],
        "usage": {"total_tokens": 15}
    }

    # Patch the AsyncClient.post method
    mocker.patch("httpx.AsyncClient.post", return_value=mock_response)

    service = AIService(api_key="test", default_model="model", system_prompt="be helpful")
    response = await service.chat(messages=[{"role": "user", "content": "hi"}])

    assert response.success is True
    assert response.content == "Hello user"
    assert response.tokens_used == 15


@pytest.mark.asyncio
async def test_ai_service_retries_on_rate_limit(mocker):
    # Mock AsyncClient.post to fail once with 429 and then succeed
    mock_response_429 = mocker.Mock(spec=httpx.Response)
    mock_response_429.status_code = 429

    mock_response_ok = mocker.Mock(spec=httpx.Response)
    mock_response_ok.status_code = 200
    mock_response_ok.json.return_value = {
        "choices": [{"message": {"content": "Finally worked"}}],
        "usage": {"total_tokens": 10}
    }

    # mock_post will return 429 then 200
    mock_post = mocker.patch("httpx.AsyncClient.post", side_effect=[mock_response_429, mock_response_ok])

    # Mock asyncio.sleep to not actually wait during tests
    mocker.patch("asyncio.sleep")

    service = AIService(api_key="test", default_model="model", system_prompt="be helpful")
    response = await service.chat(messages=[{"role": "user", "content": "hi"}])

    assert response.success is True
    assert response.content == "Finally worked"
    assert mock_post.call_count == 2


@pytest.mark.asyncio
async def test_ai_service_exhausts_retries(mocker):
    # Mock AsyncClient.post to always return 429
    mock_response_429 = mocker.Mock(spec=httpx.Response)
    mock_response_429.status_code = 429

    mock_post = mocker.patch("httpx.AsyncClient.post", return_value=mock_response_429)
    mocker.patch("asyncio.sleep")

    service = AIService(api_key="test", default_model="model", system_prompt="be helpful")
    response = await service.chat(messages=[{"role": "user", "content": "hi"}])

    assert response.success is False
    assert mock_post.call_count == 3  # _MAX_RETRIES


@pytest.mark.asyncio
async def test_ai_service_http_error(mocker):
    # Mock a 500 error
    mock_response_500 = mocker.Mock(spec=httpx.Response)
    mock_response_500.status_code = 500

    # We must mock raise_for_status to raise
    mock_response_500.raise_for_status.side_effect = httpx.HTTPStatusError(
        "500 Internal Server Error",
        request=mocker.Mock(),
        response=mock_response_500
    )

    mocker.patch("httpx.AsyncClient.post", return_value=mock_response_500)
    mocker.patch("asyncio.sleep")

    service = AIService(api_key="test", default_model="model", system_prompt="be helpful")
    response = await service.chat(messages=[{"role": "user", "content": "hi"}])

    assert response.success is False
    assert "HTTP 500" in response.error
