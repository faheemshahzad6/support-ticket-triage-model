# Third-party notices

This repository's own code is under the MIT licence (see `LICENSE`). It uses the following third-party data, models and libraries through their public interfaces. No dataset rows and no model weights are stored in this repository: `scripts/download_data.py` fetches the data at pinned revisions, and the embedding model is downloaded by sentence-transformers on first use.

## Datasets

| Dataset | Use here | Licence |
|---|---|---|
| [PolyAI/banking77](https://huggingface.co/datasets/PolyAI/banking77), revision `1846984189f2bc0ac51c6fc3a600fa9e1714e0c6` | Main dataset: training, validation and test messages with intent labels | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [bitext/Bitext-customer-support-llm-chatbot-training-dataset](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset), revision `430d1a89bd93bd1fa23c16f29dd53e73f0087443` | Second dataset: training, validation and test requests with intent labels | [CDLA-Sharing-1.0](https://cdla.dev/sharing-1-0/) |

Attribution for Banking77, as CC BY 4.0 requires: BANKING77 was created by PolyAI and published with the paper "Efficient Intent Detection with Dual Sentence Encoders" by Iñigo Casanueva, Tadas Temčinas, Daniela Gerz, Matthew Henderson and Ivan Vulić (2020). We use it unchanged, adding team and priority labels derived from its intents through our label guide.

The Bitext customer support dataset was created by Bitext Innovations. It is licensed under the Community Data License Agreement, Sharing, version 1.0, which allows commercial use; if you publish the data, or data enhanced from it, it must stay under the same licence. This repository publishes only aggregate scores computed on it, not the data.

## Model

| Model | Use here | Licence |
|---|---|---|
| [sentence-transformers/all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) | Sentence embeddings for the second classifier, not fine-tuned | Apache-2.0 |

## Libraries

| Library | Licence |
|---|---|
| [scikit-learn](https://github.com/scikit-learn/scikit-learn) | BSD-3-Clause |
| [sentence-transformers](https://github.com/huggingface/sentence-transformers) | Apache-2.0 |
| [PyTorch](https://github.com/pytorch/pytorch) | BSD-3-Clause |
| [NumPy](https://github.com/numpy/numpy) | BSD-3-Clause |
| [SciPy](https://github.com/scipy/scipy) | BSD-3-Clause |
| [pandas](https://github.com/pandas-dev/pandas) | BSD-3-Clause |
| [PyArrow](https://github.com/apache/arrow) | Apache-2.0 |
| [pytest](https://github.com/pytest-dev/pytest) | MIT |
| [Ruff](https://github.com/astral-sh/ruff) | MIT |

Licences were read on the dataset cards, the model card and the repositories on 9 December 2026.
