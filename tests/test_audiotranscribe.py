
import os
import subprocess
import unittest

from pydeepspeech.install_models import (  # pylint: disable=import-error
    MODEL_DIR,
    install_deepspeechmodules,
)

TEST_WAV = os.path.join(os.path.dirname(__file__), "test.wav")
MONO_WAV = os.path.splitext(TEST_WAV)[0] + "_mono.wav"


class PyDeepSpeechTester(unittest.TestCase):
    def test_download_and_run_audio_file(self):
        print(f"MODEL_DIR: {MODEL_DIR}", flush=True)

        # Download the default English models if either file is missing.
        model_files = (
            "deepspeech-0.9.3-models.pbmm",
            "deepspeech-0.9.3-models.scorer",
        )

        if not all(
            os.path.isfile(os.path.join(MODEL_DIR, name))
            for name in model_files
        ):
            print(
                "Default English models are missing; "
                "downloading both model files.",
                flush=True,
            )
            install_deepspeechmodules()

        for name in model_files:
            self.assertTrue(
                os.path.isfile(os.path.join(MODEL_DIR, name)),
                f"Required English model file is missing: {name}",
            )

        # Check the original audio file.
        self.assertTrue(
            os.path.isfile(TEST_WAV),
            f"Test audio file not found: {TEST_WAV}",
        )

        # Convert the audio to the format required by DeepSpeech:
        # Mono, 16000 Hz, 16-bit PCM.
        print("\nConverting test.wav to Mono WAV...", flush=True)

        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-y",
                "-i", TEST_WAV,
                "-ac", "1",
                "-ar", "16000",
                "-sample_fmt", "s16",
                "-c:a", "pcm_s16le",
                MONO_WAV,
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )

        self.assertTrue(
            os.path.isfile(MONO_WAV),
            "FFmpeg did not create the converted WAV file.",
        )

        transcript = os.path.splitext(MONO_WAV)[0] + ".txt"

        try:
            print("\nStarting DeepSpeech transcription...", flush=True)

            subprocess.check_output(
                ["pydeepspeech", "--wav_file", MONO_WAV]
            )

            self.assertTrue(
                os.path.isfile(transcript),
                "Transcription output file was not created.",
            )

            with open(transcript, "r", encoding="utf-8") as file:
                text = file.read().strip()

            print("\n========== TRANSCRIPTION ==========", flush=True)
            print(text, flush=True)
            print("===================================", flush=True)

            self.assertTrue(
                text,
                "Transcription output is empty.",
            )

        finally:
            # Remove temporary files.
            for path in (transcript, MONO_WAV):
                if os.path.exists(path):
                    os.remove(path)

    def test_pydeepspeech_installmodels(self):
        self.assertEqual(
            0,
            os.system("pydeepspeech_installmodels --help"),
        )


if __name__ == "__main__":
    unittest.main()
