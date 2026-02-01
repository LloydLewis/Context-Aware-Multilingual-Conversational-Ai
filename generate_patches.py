import os
import subprocess
from pathlib import Path

# --------- EDIT THESE ---------
WAV2LIP_DIR = Path(r'c:\Users\lloyd\Wav2Lip')                  # folder containing inference.py
CHECKPOINT  = WAV2LIP_DIR / "checkpoints" / "wav2lip_gan.pth"
FACE_VIDEO  = Path(r"C:\Users\lloyd\vr360_lipsyncoverlay\presenter_face.mp4")     # your source face video
WAV_DIR     = Path(r"C:\Users\lloyd\vr360_lipsyncoverlay\Generated\incoming")         # folder with .wav files
OUT_DIR     = Path(r"C:\Users\lloyd\vr360_lipsyncoverlay\Generated\output"

# Mouth crop for the Wav2Lip output (YOU CALIBRATE ONCE)
# Use pixels in the Wav2Lip output video resolution.
CROP_X = 520
CROP_Y = 360
CROP_W = 520
CROP_H = 260

# If your presenter background is green, set KEY_COLOR to that green.
# If NOT greenscreen, keep KEYING=False and you'll use a soft ellipse mask (below).
KEYING =    False
KEY_COLOR = "0x00FF00"  # pure green
# ------------------------------

OUT_DIR.mkdir(parents=True, exist_ok=True)

def run(cmd):
    print(" ".join(str(x) for x in cmd))
    subprocess.run(cmd, check=True)

def make_soft_ellipse_mask(mask_path, w, h):
    """
    Creates an ellipse matte video using ffmpeg's drawbox+geq trick (no external libs).
    Works as fallback if you can't key out a background.
    """
    # White ellipse on black background, same size as crop.
    # Note: this is "good enough" for demo; greenscreen mask is cleaner.
    expr = (
        "geq="
        "lum='if(lte(((X-%d)/%d)*((X-%d)/%d)+((Y-%d)/%d)*((Y-%d)/%d),1),255,0)':"
        "cb=128:cr=128"
    ) % (w//2, w//2, w//2, w//2, h//2, h//2, h//2, h//2)

    run([
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"color=c=black:s={w}x{h}:r=30",
        "-vf", expr,
        "-t", "5",  # temporary; will be replaced by trimming later
        "-pix_fmt", "yuv420p",
        str(mask_path)
    ])

def main():
    wavs = sorted(WAV_DIR.glob("*.wav"))
    if not wavs:
        print("No wav files found in:", WAV_DIR)
        return

    for wav in wavs:
        name = wav.stem
        tmp_full = OUT_DIR / f"{name}_full.mp4"
        rgb_out  = OUT_DIR / f"{name}_patch_rgb.mp4"
        msk_out  = OUT_DIR / f"{name}_patch_mask.mp4"

        # 1) Wav2Lip inference -> full talking face
        run([
            "python", str(WAV2LIP_DIR / "inference.py"),
            "--checkpoint_path", str(CHECKPOINT),
            "--face", str(FACE_VIDEO),
            "--audio", str(wav),
            "--outfile", str(tmp_full)
        ])

        # 2) Crop mouth region -> RGB patch
        run([
            "ffmpeg", "-y",
            "-i", str(tmp_full),
            "-vf", f"crop={CROP_W}:{CROP_H}:{CROP_X}:{CROP_Y}",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            str(rgb_out)
        ])

        # 3) Create mask patch
        if KEYING:
            # If greenscreen: key out green -> alpha -> extract alpha as grayscale
            # Step A: key green into alpha
            # Step B: extract alpha channel as gray video
            run([
                "ffmpeg", "-y",
                "-i", str(tmp_full),
                "-vf",
                f"crop={CROP_W}:{CROP_H}:{CROP_X}:{CROP_Y},"
                f"colorkey={KEY_COLOR}:0.25:0.10,"
                f"format=rgba,alphaextract,format=gray",
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                str(msk_out)
            ])
        else:
            # Fallback: soft ellipse matte (not perfect, but demo-friendly)
            # Make a 5s dummy ellipse and then you'll trim it in Unity by audio length anyway.
            make_soft_ellipse_mask(msk_out, CROP_W, CROP_H)

        # Optional cleanup
        # tmp_full.unlink(missing_ok=True)

        print("DONE:", name)

if __name__ == "__main__":
    main()
