
import numpy as np

from sentence_transformers import SentenceTransformer


class EmbeddingService:

    def __init__(
        self,
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        device="cpu",
        batch_size=8
    ):

        print(f"Loading embedding model: {model_name}")

        self.model_name = model_name
        self.device = device
        self.batch_size = batch_size

        self.model = SentenceTransformer(
            model_name,
            device=device
        )

        self.embedding_dimension = (
            self.model.get_embedding_dimension()
        )

        self.max_seq_length = self.model.max_seq_length

        print("Embedding model loaded successfully!")
        print("Device:", self.device)
        print("Embedding dimensions:", self.embedding_dimension)
        print("Maximum sequence length:", self.max_seq_length)
        print("Embedding batch size:", self.batch_size)

    def generate_embeddings(self, texts, batch_size=None):

        if not texts:
            return np.empty(
                (0, self.embedding_dimension),
                dtype=np.float32
            )

        batch_size = batch_size or self.batch_size

        # Validate input types and token limits
        for index, text in enumerate(texts):

            if not isinstance(text, str) or not text.strip():
                raise ValueError(
                    f"Input {index} is empty or is not a string"
                )

            tokens = self.model.tokenizer(
                text,
                add_special_tokens=True,
                truncation=False
            )["input_ids"]

            if len(tokens) > self.max_seq_length:
                raise ValueError(
                    f"Input {index} contains {len(tokens)} tokens. "
                    f"Model limit is {self.max_seq_length}. "
                    "Reduce chunk size or contextualized text."
                )

        # Sentence Transformers processes inputs internally
        # in batches, avoiding one huge model inference operation.
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        return np.asarray(
            embeddings,
            dtype=np.float32
        )

    def generate_query_embedding(self, question):

        embedding = self.generate_embeddings(
            [question],
            batch_size=1
        )

        return embedding[0]
