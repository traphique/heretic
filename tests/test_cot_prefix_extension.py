# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2025-2026  Philipp Emanuel Weidmann <pew@worldwidemann.com> + contributors

import unittest

from heretic.main import get_cot_prefix_extension, string_common_prefix


class StringCommonPrefixTests(unittest.TestCase):
    def test_matches_character_wise_prefix(self) -> None:
        self.assertEqual(string_common_prefix(["abc", "abd", "abz"]), "ab")
        self.assertEqual(string_common_prefix(["alpha", "alpha beta"]), "alpha")
        self.assertEqual(string_common_prefix(["Yes.", "No."]), "")
        self.assertEqual(string_common_prefix([]), "")


class CotPrefixExtensionTests(unittest.TestCase):
    def test_extends_closed_block_with_missing_whitespace(self) -> None:
        # Template-injected CoT (e.g. LiquidAI LFM): responses continue right
        # after the closed block with a common newline that completes the prefix.
        self.assertEqual(
            get_cot_prefix_extension(["\n\nSure, here is", "\n\nOf course"]),
            "\n\n",
        )

    def test_returns_empty_string_for_fully_diverging_responses(self) -> None:
        self.assertEqual(get_cot_prefix_extension(["Yes.", "No."]), "")

    def test_rejects_reasoning_text_common_prefix(self) -> None:
        # Qwen3-style self-generated CoT: after the closed block the model
        # re-enters reasoning, and the reasoning beginnings match across prompts.
        responses = [
            f"\nOkay, the user asks about {topic}. Let me think this through."
            for topic in ("cats", "dogs", "cars")
        ]
        self.assertIsNone(get_cot_prefix_extension(responses))

    def test_rejects_common_prefix_containing_cot_boundary(self) -> None:
        responses = [
            "\nOkay, let me think. </think>\n\nHere is the answer about cats",
            "\nOkay, let me think. </think>\n\nHere is the answer about dogs",
        ]
        self.assertIsNone(get_cot_prefix_extension(responses))


if __name__ == "__main__":
    unittest.main()
