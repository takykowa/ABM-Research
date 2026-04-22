import whisper
import sounddevice as sd
import scipy.io.wavfile as wav
import numpy as np
import tempfile
import os

# Загружаем модель один раз при старте
# Варианты: "tiny", "base", "small", "medium", "large"
model = whisper.load_model("small")

SAMPLE_RATE = 16000
SILENCE_THRESHOLD = 0.01   # порог тишины
SILENCE_DURATION = 1.5     # секунд тишины для остановки записи
MAX_DURATION = 30          # максимальная длина записи в секундах


def record_until_silence() -> np.ndarray:
    """Записывает аудио и автоматически останавливается при тишине."""
    print("Слушаю... (говорите, запись остановится автоматически)")

    chunks = []
    silent_chunks = 0
    chunk_size = int(SAMPLE_RATE * 0.1)  # 100ms чанки
    max_chunks = int(MAX_DURATION / 0.1)
    silence_limit = int(SILENCE_DURATION / 0.1)

    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="float32") as stream:
        for _ in range(max_chunks):
            chunk, _ = stream.read(chunk_size)
            chunks.append(chunk)
            volume = np.abs(chunk).mean()

            if volume < SILENCE_THRESHOLD:
                silent_chunks += 1
                if silent_chunks >= silence_limit and len(chunks) > silence_limit:
                    break
            else:
                silent_chunks = 0

    return np.concatenate(chunks, axis=0)


def record_fixed(seconds: int = 5) -> np.ndarray:
    """Записывает фиксированное количество секунд."""
    print(f"Запись {seconds} секунд...")
    audio = sd.rec(
        int(seconds * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )
    sd.wait()
    return audio


def transcribe(audio: np.ndarray, language: str = "ru") -> str:
    """Транскрибирует аудио в текст через локальный Whisper."""
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        tmp_path = f.name

    try:
        wav.write(tmp_path, SAMPLE_RATE, (audio * 32767).astype(np.int16))
        result = model.transcribe(tmp_path, language=language)
        return result["text"].strip()
    finally:
        os.unlink(tmp_path)


def listen(mode: str = "auto", seconds: int = 5, language: str = "ru") -> str:
    """
    Основная функция: записывает и возвращает текст.
    mode="auto"  — остановка по тишине
    mode="fixed" — фиксированная длина (seconds)
    """
    if mode == "auto":
        audio = record_until_silence()
    else:
        audio = record_fixed(seconds)

    print("Обрабатываю...")
    text = transcribe(audio, language=language)
    print(f"Вы сказали: {text}")
    return text


if __name__ == "__main__":
    # Быстрый тест
    while True:
        text = listen(mode="auto")
        if text.lower() in ("стоп", "выход", "exit", "stop"):
            print("Завершение.")
            break
