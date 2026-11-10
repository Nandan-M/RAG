import re
import unicodedata

class DocumentNormalizer:
    
    @staticmethod
    def normalize(text: str) -> str:

        if not text:
            return ""

        # Normalize Unicode characters
        text = unicodedata.normalize("NFKC", text)

        # Normalize line endings
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        # Remove null characters
        text = text.replace("\x00", "")

        # Remove unwanted control characters
        text = "".join(
            char for char in text
            if char in "\n\t" or not unicodedata.category(char).startswith("C")
        )

        # Remove trailing spaces from each line
        lines = [
            line.rstrip()
            for line in text.split("\n")
        ]

        text = "\n".join(lines)

        # Reduce excessive blank lines
        text = re.sub(r"\n{3,}", "\n\n", text)

        # Remove unnecessary spaces between words
        text = re.sub(r"[ \t]+", " ", text)

        return text.strip()