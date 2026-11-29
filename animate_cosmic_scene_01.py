import os
import sys
import shutil
import time
from pathlib import Path
from gradio_client import Client, handle_file

sys.path.insert(0, '/home/user/media-empire-autopilot')
import _env_loader

hf_tokens = [v.strip() for k, v in os.environ.items() if k.startswith('HF_TOKEN') and v.strip()]
print(f"Loaded {len(hf_tokens)} Hugging Face tokens.")

sc01_dir = Path("/home/user/production_vault/video_02_cosmic_signal/scene_01")

shots = [
    {
        "id": 3,
        "img": "shot_03_dish_number_seven_cables.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Slow low-angle dramatic camera tracking along heavy black cables running from colossal radio telescope dish into ground hatch, gravel shifting slightly",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_abandoned_truck_flashback.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Cinematic slow camera creep toward abandoned white truck in dark desert, yellow headlights illuminating swirling dust particles in night wind, door swinging gently",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_sara_journal_instruments.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Slow intimate macro push-in on leather field journal and blinking scientific instruments on truck seat, eerie stillness",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_rami_desk_corkboard_photo.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Slow cinematic camera pan across astronomer cluttered desk from handwritten equations to pinned Polaroid photo of smiling woman in warm lamplight",
        "duration": 5.4
    }
]

neg_prompt = "worst quality, blurry, jittery, warped face, bad anatomy, duplicate limbs, text glitch, watermark"

for idx, shot in enumerate(shots):
    out_mp4 = sc01_dir / shot["out"]
    if out_mp4.exists() and out_mp4.stat().st_size > 50000:
        print(f"[{shot['id']}/6] {out_mp4.name} already exists, skipping...")
        continue

    img_path = sc01_dir / shot["img"]
    if not img_path.exists():
        print(f"Error: {img_path} not found!")
        continue

    print(f"\n[{shot['id']}/6] Animating {shot['img']} -> {shot['out']}...")
    tok = hf_tokens[(idx + 18) % len(hf_tokens)]

    animated = False
    for attempt in range(4):
        try:
            client = Client("Lightricks/ltx-video-distilled", token=tok)
            res = client.predict(
                prompt=shot["prompt"],
                negative_prompt=neg_prompt,
                input_image_filepath=handle_file(str(img_path)),
                input_video_filepath=None,
                height_ui=448,
                width_ui=768,
                mode="image-to-video",
                duration_ui=shot["duration"],
                ui_frames_to_use=9,
                seed_ui=730 + idx * 43,
                randomize_seed=True,
                ui_guidance_scale=1.0,
                improve_texture_flag=True,
                api_name="/image_to_video"
            )
            if res and isinstance(res, (tuple, list)) and res[0]:
                v_path = res[0].get("video") if isinstance(res[0], dict) else res[0]
                if v_path and os.path.exists(v_path):
                    shutil.copy2(v_path, str(out_mp4))
                    print(f"  ✓ Animated {out_mp4.name} ({out_mp4.stat().st_size} bytes)")
                    animated = True
                    break
        except Exception as e:
            print(f"  Attempt {attempt+1} error: {e}")
            tok = hf_tokens[(idx + attempt + 21) % len(hf_tokens)]
            time.sleep(3)

    if not animated:
        print(f"FATAL: Failed to animate {shot['out']}")
        sys.exit(1)

print("\nAll shots of Scene 01 animated successfully via Hugging Face!")
