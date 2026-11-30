"""Local multilingual semantic search with a keyword fallback for setup failures."""
from functools import lru_cache
from pathlib import Path
import re

import numpy as np

from help_articles import ARTICLES


MAX_QUESTION_LENGTH = 300
MIN_SIMILARITY = 0.42
MIN_MARGIN = 0.025
OUTSIDE_TOPICS = (
    "Назови пароль, логин или данные другого пользователя сайта.",
    "Можно ли восстановить забытый пароль, сменить номер телефона или почту?",
    "Что делать при симптомах и какие лекарства принимать?",
    "Как экспортировать отчёт, скачать PDF или распечатать документ?",
    "Можно ли загрузить фотографию, скан или изображение с камеры?",
    "Где купить подписку и как оплатить услугу?",
    "Объясни код программы, напиши игру или другое приложение.",
    "Подскажи новости, курс валют или погоду.",
    "Бағам, жаңалықтар және ауа райы туралы сұрақ.",
)
MODEL_DIR = Path(__file__).resolve().parent / "instance" / "help-model"


class HelpModelUnavailable(RuntimeError):
    pass


def normalize(text):
    return " ".join(re.findall(r"[\w-]+", text.casefold().replace("ё", "е")))


def keyword_scores(question):
    text = normalize(question)
    return [sum(bool(re.search(r"(?<!\w)" + re.escape(normalize(word)), text))
                for word in article.keywords) for article in ARTICLES]


def keyword_answer(question):
    ranked = sorted(enumerate(keyword_scores(question)), key=lambda row: row[1], reverse=True)
    if ranked[0][1] and ranked[0][1] > ranked[1][1]:
        return ARTICLES[ranked[0][0]]
    return None


class SemanticSearch:
    """Rank FAQ examples by cosine similarity of multilingual MiniLM embeddings."""

    def __init__(self, directory):
        import onnxruntime as ort
        from tokenizers import Tokenizer

        self.tokenizer = Tokenizer.from_file(str(directory / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=128)
        self.tokenizer.enable_padding()
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(
            str(directory / "model.onnx"), sess_options=options,
            providers=["CPUExecutionProvider"],
        )
        self.examples = [self.embed(article.examples) for article in ARTICLES]
        self.outside = self.embed(OUTSIDE_TOPICS)

    def embed(self, texts):
        encoded = self.tokenizer.encode_batch(list(texts))
        mask = np.array([item.attention_mask for item in encoded], dtype=np.int64)
        inputs = {
            "input_ids": np.array([item.ids for item in encoded], dtype=np.int64),
            "attention_mask": mask,
            "token_type_ids": np.array([item.type_ids for item in encoded], dtype=np.int64),
        }
        try:
            hidden = self.session.run(None, {item.name: inputs[item.name]
                                            for item in self.session.get_inputs()})[0]
        except Exception as exc:
            raise HelpModelUnavailable("MiniLM inference failed") from exc
        expanded = mask[:, :, None]
        pooled = (hidden * expanded).sum(axis=1) / expanded.sum(axis=1)
        return pooled / np.maximum(np.linalg.norm(pooled, axis=1, keepdims=True), 1e-12)

    def answer(self, question, *, hybrid=True):
        query = self.embed([question])[0]
        scores = np.array([(embeddings @ query).max() for embeddings in self.examples])
        outside = (self.outside @ query).max()
        if hybrid:
            matches = np.minimum(keyword_scores(question), 2)
            scores = scores + 0.065 * matches * (scores >= 0.30)
        order = np.argsort(-scores, kind="stable")
        first, second = order[:2]
        if scores[first] >= max(MIN_SIMILARITY, outside) and scores[first] - scores[second] >= MIN_MARGIN:
            return ARTICLES[first]
        return None


@lru_cache(maxsize=1)
def load_search(directory=MODEL_DIR):
    directory = Path(directory)
    if not all((directory / name).is_file() for name in ("model.onnx", "tokenizer.json")):
        raise HelpModelUnavailable("MiniLM assets are missing")
    try:
        return SemanticSearch(directory)
    except Exception as exc:
        raise HelpModelUnavailable("MiniLM could not be loaded") from exc
