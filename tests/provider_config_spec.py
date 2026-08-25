import os
import unittest
from unittest.mock import patch

from src.utils.config import Config


class ProviderConfigSpec(unittest.TestCase):
    def test_deepseek_remains_default(self):
        with patch.dict(os.environ, {}, clear=True):
            config = Config()
            self.assertEqual(config.llm_provider, "deepseek")
            self.assertEqual(config.llm_base_url, "https://api.deepseek.com/v1")
            self.assertEqual(config.llm_model, "deepseek-chat")
            self.assertIsNone(config.llm_max_tokens)

    def test_atlas_defaults_are_opt_in(self):
        with patch.dict(
            os.environ,
            {"LLM_PROVIDER": "atlas", "ATLASCLOUD_API_KEY": "test-key"},
            clear=True,
        ):
            config = Config()
            self.assertEqual(config.llm_api_key, "test-key")
            self.assertEqual(config.llm_base_url, "https://api.atlascloud.ai/v1")
            self.assertEqual(config.llm_model, "deepseek-ai/deepseek-v4-pro")
            self.assertEqual(config.llm_max_tokens, 8192)

    def test_generic_overrides_apply_to_atlas(self):
        with patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "atlas",
                "ATLASCLOUD_API_KEY": "test-key",
                "LLM_BASE_URL": "https://example.test/v1/",
                "LLM_MODEL": "example/model",
                "LLM_MAX_TOKENS": "4096",
            },
            clear=True,
        ):
            config = Config()
            self.assertEqual(config.llm_base_url, "https://example.test/v1")
            self.assertEqual(config.llm_model, "example/model")
            self.assertEqual(config.llm_max_tokens, 4096)

    def test_unknown_provider_is_rejected(self):
        with patch.dict(os.environ, {"LLM_PROVIDER": "unknown"}, clear=True):
            with self.assertRaisesRegex(ValueError, "LLM_PROVIDER"):
                Config().llm_provider

    def test_max_tokens_rejects_too_small_values(self):
        with patch.dict(os.environ, {"LLM_MAX_TOKENS": "511"}, clear=True):
            with self.assertRaisesRegex(ValueError, "at least 512"):
                Config().llm_max_tokens


if __name__ == "__main__":
    unittest.main()
