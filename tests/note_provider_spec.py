import json
import os
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from src.steps.note import step_generate_note


class NoteProviderSpec(unittest.TestCase):
    @staticmethod
    def _stream(*contents):
        return [
            SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=content))])
            for content in contents
        ]

    def test_atlas_provider_reaches_openai_compatible_client(self):
        video_id = "provider-spec"
        temp_dir = Path(__file__).parent.parent / "temp" / video_id
        temp_dir.mkdir(parents=True, exist_ok=True)
        (temp_dir / "transcript_raw.md").write_text("A short transcript", encoding="utf-8")

        client = MagicMock()
        client.chat.completions.create.return_value = self._stream("atlas ", "note")

        with patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "atlas",
                "ATLASCLOUD_API_KEY": "test-key",
                "LLM_MODEL": "dots-studio/dots-3-note-prev-free",
            },
            clear=True,
        ), patch("openai.OpenAI", return_value=client) as openai_client:
            note_path = step_generate_note(video_id, system_prompt="Return a concise note.")

        openai_client.assert_called_once_with(
            api_key="test-key", base_url="https://api.atlascloud.ai/v1"
        )
        call = client.chat.completions.create.call_args.kwargs
        self.assertEqual(call["model"], "dots-studio/dots-3-note-prev-free")
        self.assertTrue(call["stream"])
        self.assertEqual(call["max_tokens"], 8192)
        self.assertEqual(note_path.read_text(encoding="utf-8"), "atlas note")
        note_info = json.loads((temp_dir / "note_info.json").read_text(encoding="utf-8"))
        self.assertEqual(note_info["provider"], "atlas")
        self.assertEqual(note_info["model"], "dots-studio/dots-3-note-prev-free")

    def test_deepseek_default_request_is_unchanged(self):
        video_id = "deepseek-provider-spec"
        temp_dir = Path(__file__).parent.parent / "temp" / video_id
        temp_dir.mkdir(parents=True, exist_ok=True)
        (temp_dir / "transcript_raw.md").write_text("A short transcript", encoding="utf-8")

        client = MagicMock()
        client.chat.completions.create.return_value = self._stream("deepseek note")

        with patch.dict(
            os.environ,
            {"DEEPSEEK_API_KEY": "test-key"},
            clear=True,
        ), patch("openai.OpenAI", return_value=client) as openai_client:
            step_generate_note(video_id, system_prompt="Return a concise note.")

        openai_client.assert_called_once_with(
            api_key="test-key", base_url="https://api.deepseek.com/v1"
        )
        call = client.chat.completions.create.call_args.kwargs
        self.assertEqual(call["model"], "deepseek-chat")
        self.assertNotIn("max_tokens", call)


if __name__ == "__main__":
    unittest.main()
