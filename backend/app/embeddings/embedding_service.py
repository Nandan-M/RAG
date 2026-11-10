from sentence_transformers import SentenceTransformer
import numpy as np


class EmbeddingService:

    def __init__(
        self,
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    ):

        print(f"Loading embedding model: {model_name}")

        self.model = SentenceTransformer(
            model_name,
            device="cpu"
        )

        self.model_name = model_name
        self.embedding_dimension = self.model.get_embedding_dimension()

        print("Embedding model loaded!")
        print("Embedding dimensions:", self.embedding_dimension)

    def generate_embeddings(self, texts, batch_size=32):

        if not texts:
            return np.empty(
                (0, self.embedding_dimension),
                dtype=np.float32
            )

        # Check for text that exceeds the model's token limit
        for index, text in enumerate(texts):

            tokens = self.model.tokenizer(
                text,
                add_special_tokens=True,
                truncation=False
            )["input_ids"]

            if len(tokens) > self.model.max_seq_length:
                raise ValueError(
                    f"Input {index} contains {len(tokens)} tokens. "
                    f"Model limit is {self.model.max_seq_length}. "
                    "Reduce the chunk size or contextualized text."
                )

        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        return embeddings.astype(np.float32)

    def generate_query_embedding(self, question):

        embedding = self.generate_embeddings(
            [question],
            batch_size=1
        )

        return embedding[0]