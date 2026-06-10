import whisper
import torch

_MODEL_NAME = "medium"
_model = None

def get_whisper_model():
    global _model
    if _model is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"[Whisper] Chargement du modèle '{_MODEL_NAME}' sur {device}...")
        _model = whisper.load_model(_MODEL_NAME, device=device)
        print(f"[Whisper] Modèle prêt.")
    return _model

def transcribe_audio(audio_path: str) -> str:
    model = get_whisper_model()
    result = model.transcribe(
        audio_path,
        language="fr",
        task="transcribe",
        verbose=False,
        fp16=torch.cuda.is_available(),
    )
    return result["text"].strip()
