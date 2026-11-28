import subprocess
import tempfile
import shutil
import os
from typing import BinaryIO
import io

def run (file_stream: BinaryIO) -> BinaryIO:
    # Save the upload to a temp file. ffprobe/ffmpeg need a seekable file
    with tempfile.TemporaryDirectory() as tmp_dir:
        input_path = os.path.join(tmp_dir, "input")
        with open(input_path, "wb") as f:
            shutil.copyfileobj(file_stream, f)

        # Let ffprobe validate the file.
        # Accept anything ffmpeg can read, as long as it has an audio track.
        probe = subprocess.run(
            ["ffprobe", 
             "-v", "error",
             "-select_streams", "a",
             "-show_entries", "stream=index",
             "-of", "csv=p=0",
             input_path],
            capture_output=True,
            text=True,
        )
        if probe.returncode != 0:
            raise ValueError("Could not read file. Valid audio and video formats only.")
        if not probe.stdout.strip():
            raise ValueError("File has no audio track.")

        command = ["ffmpeg", "-y",
                       "-i", input_path,
                       "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", # normalize volume levels
                       "-ar", "16000", # standarize to 16 kHz audio (standard for models)
                       "-ac", "1", # make audio mono
                       "-f", "wav", # convert to wav
                       "pipe:1"
                        ]

        result = subprocess.run(
            command,
            capture_output=True,
        )
        if result.returncode != 0:
            raise ValueError("Could not convert file audio.")

    output_io = io.BytesIO(result.stdout)
    output_io.seek(0)
    output_io.name = "audio.wav"
    return output_io
