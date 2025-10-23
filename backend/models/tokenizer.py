class TokenizerWrapper:
    def __init__(self, model_name):
        from transformers import T5Tokenizer
        self.tokenizer = T5Tokenizer.from_pretrained(model_name)

    def encode(self, text):
        return self.tokenizer.encode(text, return_tensors='pt')

    def decode(self, tokens):
        return self.tokenizer.decode(tokens, skip_special_tokens=True)

    def tokenize(self, text):
        return self.tokenizer.tokenize(text)

    def get_vocab_size(self):
        return self.tokenizer.vocab_size

    def save(self, path):
        self.tokenizer.save_pretrained(path)

    def load(self, path):
        from transformers import T5Tokenizer
        self.tokenizer = T5Tokenizer.from_pretrained(path)