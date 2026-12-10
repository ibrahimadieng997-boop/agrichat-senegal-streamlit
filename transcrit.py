"""
Transcription locale AgriChat avec Whosper-large-v2.
Le modèle est un adaptateur PEFT appliqué à openai/whisper-large-v2.
"""

import os
from functools import lru_cache

import torch
from peft import PeftModel
from transformers import (
    AutoModelForSpeechSeq2Seq,
    AutoProcessor,
    pipeline,
)


DEFAULT_ADAPTER_ID = "CAYTU/whosper-large-v2"
DEFAULT_BASE_MODEL = "openai/whisper-large-v2"


class WhosperTranscriber:
    """Charge l'adaptateur Whosper et transcrit un fichier audio."""

    def __init__(self, model_id: str = DEFAULT_ADAPTER_ID):
        self.model_id = model_id or DEFAULT_ADAPTER_ID
        self.base_model_id = DEFAULT_BASE_MODEL

        self.device = 0 if torch.cuda.is_available() else -1
        self.torch_dtype = (
            torch.float16 if torch.cuda.is_available() else torch.float32
        )

        try:
            # Le processor du modèle de base fournit le tokenizer et le
            # feature extractor Whisper. L'adaptateur PEFT contient les poids LoRA.
            # Le dépôt Whosper fournit aussi ses fichiers tokenizer/processor
            # adaptés (vocabulaire et tokens ajoutés).
            self.processor = AutoProcessor.from_pretrained(
                self.model_id,
                trust_remote_code=False,
            )

            base_model = AutoModelForSpeechSeq2Seq.from_pretrained(
                self.base_model_id,
                torch_dtype=self.torch_dtype,
                low_cpu_mem_usage=True,
                use_safetensors=True,
            )

            self.model = PeftModel.from_pretrained(
                base_model,
                self.model_id,
                is_trainable=False,
            )

            self.model.eval()

            # Le processor/adaptateur peut définir forced_decoder_ids.
            # On laisse generate(task="transcribe") piloter la tâche pour éviter
            # le conflit signalé par Transformers.
            generation_config = getattr(self.model, "generation_config", None)
            if generation_config is not None:
                generation_config.forced_decoder_ids = None

            self.asr = pipeline(
                task="automatic-speech-recognition",
                model=self.model,
                tokenizer=self.processor.tokenizer,
                feature_extractor=self.processor.feature_extractor,
                device=self.device,
                torch_dtype=self.torch_dtype,
                chunk_length_s=30,
                batch_size=1,
            )

        except Exception as exc:
            raise RuntimeError(
                "Échec du chargement de Whosper. Vérifiez les versions "
                "torch/transformers/peft, l'accès Hugging Face et la mémoire "
                f"disponible. Cause : {type(exc).__name__}: {exc}"
            ) from exc

    def transcribe_audio(self, audio_path: str):
        """Retourne un dictionnaire {'text': ...}, compatible avec app.py."""
        if not audio_path or not os.path.isfile(audio_path):
            raise FileNotFoundError(f"Fichier audio introuvable : {audio_path}")

        if os.path.getsize(audio_path) == 0:
            raise ValueError("Le fichier audio est vide.")

        try:
            with torch.inference_mode():
                result = self.asr(
                    audio_path,
                    generate_kwargs={"task": "transcribe"},
                )

            if isinstance(result, dict):
                return {"text": str(result.get("text", "")).strip()}

            return {"text": str(result).strip()}

        except Exception as exc:
            raise RuntimeError(
                f"Erreur pendant la transcription audio : {type(exc).__name__}: {exc}"
            ) from exc
