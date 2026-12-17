import unittest

from neurix_model.tool_calls import parse_tool_call


TOOLS = [{"type": "function", "function": {"name": "open_app"}}]


class ToolCallParserTests(unittest.TestCase):
    def test_plain_text_is_not_a_tool_call(self):
        self.assertIsNone(parse_tool_call("Hello there.", TOOLS))

    def test_nested_json_arguments_are_parsed(self):
        text = '<tool_call>{"name":"open_app","arguments":{"options":{"mode":"safe"}}}</tool_call>'
        self.assertEqual(
            parse_tool_call(text, TOOLS),
            {"name": "open_app", "arguments": {"options": {"mode": "safe"}}},
        )

    def test_malformed_json_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_tool_call('<tool_call>{"name":</tool_call>', TOOLS)

    def test_unknown_tool_is_rejected(self):
        text = '<tool_call>{"name":"delete_everything","arguments":{}}</tool_call>'
        with self.assertRaises(ValueError):
            parse_tool_call(text, TOOLS)

    def test_multiple_tool_calls_are_rejected(self):
        text = (
            '<tool_call>{"name":"open_app","arguments":{}}</tool_call>'
            '<tool_call>{"name":"open_app","arguments":{}}</tool_call>'
        )
        with self.assertRaises(ValueError):
            parse_tool_call(text, TOOLS)

    def test_missing_closing_tag_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_tool_call('<tool_call>{"name":"open_app","arguments":{}}', TOOLS)

    def test_prefix_text_is_rejected(self):
        text = 'I will do that. <tool_call>{"name":"open_app","arguments":{}}</tool_call>'
        with self.assertRaises(ValueError):
            parse_tool_call(text, TOOLS)

    def test_trailing_text_is_rejected(self):
        text = '<tool_call>{"name":"open_app","arguments":{}}</tool_call>extra'
        with self.assertRaises(ValueError):
            parse_tool_call(text, TOOLS)


if __name__ == "__main__":
    unittest.main()
