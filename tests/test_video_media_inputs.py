"""Local checks for video inputs. No Agnes requests are made."""

import unittest
from unittest.mock import patch

from agnes_2_5_flash_mcp.agnes_client import create_video
from agnes_2_5_flash_mcp.validation import validate_video


class VideoMediaInputTests(unittest.TestCase):
    def validate(self, **overrides):
        args = dict(
            mode="reference",
            seconds="5",
            size="720P",
            aspect_ratio="16:9",
            first_frame=None,
            last_frame=None,
            images=None,
            audios=None,
            videos=None,
        )
        args.update(overrides)
        validate_video(**args)

    def test_reference_accepts_urls_and_data_uris(self):
        self.validate(images=["https://example.com/image.png", "data:image/png;base64,AA=="])
        self.validate(audios=["https://example.com/audio.mp3"])

    def test_reference_rejects_invalid_media_entries(self):
        for name in ("images", "audios"):
            for value in ("", "  ", None, 42):
                with self.subTest(name=name, value=value):
                    with self.assertRaisesRegex(ValueError, name + ": each entry"):
                        self.validate(**{name: [value]})

    def test_media_must_be_a_list(self):
        for name in ("images", "audios"):
            with self.subTest(name=name):
                with self.assertRaisesRegex(ValueError, name + " must be a list"):
                    self.validate(**{name: "https://example.com/file"})

    def test_invalid_frames_are_rejected(self):
        for name in ("first_frame", "last_frame"):
            for value in ("  ", 42):
                with self.subTest(name=name, value=value):
                    with self.assertRaisesRegex(ValueError, name):
                        self.validate(mode="keyframe", **{name: value})

    def test_invalid_media_is_rejected_before_network_request(self):
        with patch("agnes_2_5_flash_mcp.agnes_client.httpx.post") as post:
            with self.assertRaisesRegex(ValueError, "images: each entry"):
                create_video(
                    "unused", "https://example.com/v1", "test", "reference",
                    images=["  "],
                )
            post.assert_not_called()


if __name__ == "__main__":
    unittest.main()
