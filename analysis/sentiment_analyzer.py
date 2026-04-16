import time
from transformers import pipeline
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    """
    Wrapper del modelo HuggingFace para análisis de sentimiento.
    Usa cardiffnlp/twitter-xlm-roberta-base-sentiment
    que funciona muy bien con español e inglés.
    """
    _instance = None
    _pipeline = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load_model(self):
        if self._pipeline is None:
            logger.info("Cargando modelo de sentimiento...")
            self._pipeline = pipeline(
                "text-classification",
                model="cardiffnlp/twitter-xlm-roberta-base-sentiment",
                top_k=None,  # retorna scores de todas las clases
                truncation=True,
                max_length=512,
            )
            logger.info("Modelo cargado correctamente.")
        return self._pipeline

    def analyze(self, text: str) -> dict:
        """
        Analiza un texto y retorna:
        {
            'sentiment': 'positive'|'negative'|'neutral',
            'score': float,           # confianza de la clase ganadora
            'positive': float,
            'negative': float,
            'neutral': float,
        }
        """
        if not text or not text.strip():
            return self._empty_result()

        model = self.load_model()

        try:
            results = model(text[:512])[0]  # lista de {label, score}
            scores = {r['label'].lower(): r['score'] for r in results}

            # El modelo usa 'positive', 'negative', 'neutral'
            positive = scores.get('positive', 0.0)
            negative = scores.get('negative', 0.0)
            neutral  = scores.get('neutral',  0.0)

            sentiment = max(scores, key=scores.get)

            return {
                'sentiment': sentiment,
                'score': scores[sentiment],
                'positive': positive,
                'negative': negative,
                'neutral':  neutral,
            }
        except Exception as e:
            logger.error(f"Error analizando texto: {e}")
            return self._empty_result()

    def analyze_batch(self, texts: list[str]) -> list[dict]:
        """Analiza una lista de textos de golpe (más eficiente)."""
        if not texts:
            return []

        model = self.load_model()
        cleaned = [t[:512] if t else " " for t in texts]

        try:
            results = model(cleaned)
            output = []
            for result in results:
                scores = {r['label'].lower(): r['score'] for r in result}
                positive = scores.get('positive', 0.0)
                negative = scores.get('negative', 0.0)
                neutral  = scores.get('neutral',  0.0)
                sentiment = max(scores, key=scores.get)
                output.append({
                    'sentiment': sentiment,
                    'score': scores[sentiment],
                    'positive': positive,
                    'negative': negative,
                    'neutral':  neutral,
                })
            return output
        except Exception as e:
            logger.error(f"Error en batch: {e}")
            return [self._empty_result() for _ in texts]

    def _empty_result(self):
        return {
            'sentiment': 'neutral',
            'score': 0.0,
            'positive': 0.0,
            'negative': 0.0,
            'neutral':  1.0,
        }


# Instancia global (singleton)
analyzer = SentimentAnalyzer()