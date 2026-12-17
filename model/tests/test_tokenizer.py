import unittest
from neurix_model.tokenizer import ByteTokenizer, BOS_ID, EOS_ID, PAD_ID, VOCAB_SIZE

class ByteTokenizerTests(unittest.TestCase):
    def test_round_trip_ascii_and_persian(self):
        tokenizer = ByteTokenizer()
        text = "NeurixControl سلام"
        ids = tokenizer.encode(text)
        self.assertEqual(tokenizer.decode(ids), text)

    def test_special_tokens(self):
        tokenizer = ByteTokenizer()
        ids = tokenizer.encode("test", add_bos=True, add_eos=True)
        self.assertEqual(ids[0], BOS_ID)
        self.assertEqual(ids[-1], EOS_ID)
        self.assertEqual(tokenizer.pad_id, PAD_ID)
        self.assertEqual(tokenizer.vocab_size, VOCAB_SIZE)

if __name__ == "__main__":
    unittest.main()
