from backend.app.embeddings.embedding_service import EmbeddingService


def main():

    service = EmbeddingService()

    sentences = [
        "Employees are entitled to 20 days of annual leave.",

        "Workers receive paid vacation days every year.",

        "The company provides medical insurance to employees.",

        "Employees must complete security training."
    ]

    embeddings = service.generate_embeddings(sentences)

    print("\n========== EMBEDDING RESULTS ==========")

    print("Number of sentences:", len(sentences))

    print("Embedding shape:", embeddings.shape)

    print("Vector dimensions:", len(embeddings[0]))

    print("\nFirst sentence embedding:")

    print(embeddings[0])

    print("\nVector magnitude:")

    print(round(float(np.linalg.norm(embeddings[0])), 4))


if __name__ == "__main__":

    import numpy as np

    main()