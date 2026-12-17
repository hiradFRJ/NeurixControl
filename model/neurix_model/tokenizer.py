"""UTF-8 byte tokenizer: no external vocabulary or pretrained tokenizer."""
PAD_ID, BOS_ID, EOS_ID, BYTE_OFFSET = 0, 1, 2, 3
VOCAB_SIZE = 259

class ByteTokenizer:
    vocab_size = VOCAB_SIZE
    pad_id, bos_id, eos_id = PAD_ID, BOS_ID, EOS_ID

    def encode(self, text: str, *, add_bos: bool = False, add_eos: bool = False) -> list[int]:
        ids = [b + BYTE_OFFSET for b in text.encode("utf-8")]
        if add_bos:
            ids.insert(0, BOS_ID)
        if add_eos:
            ids.append(EOS_ID)
        return ids

    def decode(self, ids: list[int]) -> str:
        raw = bytes(i - BYTE_OFFSET for i in ids if BYTE_OFFSET <= i < VOCAB_SIZE)
        return raw.decode("utf-8", errors="replace")
