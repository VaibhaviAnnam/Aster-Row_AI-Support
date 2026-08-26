import os
import pytest
from dotenv import load_dotenv
from google import genai

load_dotenv()


@pytest.mark.skipif(
    os.getenv("RUN_GEMINI_TEST") != "1",
    reason="Gemini API test disabled by default"
)
def test_gemini():
    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents="Say hello in one short sentence."
    )

    assert response.text