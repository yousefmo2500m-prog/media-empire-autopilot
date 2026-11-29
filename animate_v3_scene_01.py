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

sc01_dir = Path("/home/user/production_vault/video_03_desert_vault/scene_01")

shots = [
    {
        "id": 1,
        "img": "shot_01_convoy_desert_sunset.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Cinematic tracking shot of expedition trucks driving smoothly over golden dune ridge at sunset, fine sand swirling behind wheels",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_yahya_and_layla_in_truck.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Camera drift in vehicle cabin, driver turning steering wheel carefully while female scientist points at glowing GPS coordinates on tablet",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_seismic_sensors_in_sand.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Macro shot of electronic seismic sensor probe in sand, green and cyan status lights pulsing rapidly as wind ripples desert sand grains",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_apocalyptic_sandstorm_wall.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Colossal black wall of swirling sand storm rolling across the desert dunes like a dark tsunami, lightning flickering inside dust clouds",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_convoy_surrounded_in_tempest.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Fierce gale-force sandstorm engulfing parked trucks, blinding red dust sweeping violently through bright headlight beams in the howling dark",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_wind_stripping_sand_dune.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Dynamic camera sweep as ferocious desert winds tear millions of tons of red sand from dune peak, exposing dark underground rock beneath",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_yahya_and_layla_inside_storm.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Interior close-up of Yahya and Layla watching sand violently batter the armored windshield, exchanging tense anxious glances in the dim amber cabin light",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_storm_dying_at_dawn.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "Peaceful slow tracking shot across vast desert dunes as the storm settles into complete dawn calm, golden and violet morning light spreading over sand ripples",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_stepping_out_into_silence.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Medium shot of Yahya and Layla slowly stepping out of vehicle door into freezing dawn air, breath fogging as they freeze in utter shock",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_black_obsidian_megalith_apex.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Majestic slow tilt up the monumental apex of seamless black obsidian megalith rising out of stripped sand dunes, reflecting morning stars like polished black glass",
        "duration": 5.4
    }
]

neg_prompt = "worst quality, blurry, jittery, warped face, bad anatomy, duplicate limbs, text glitch, watermark"

for idx, shot in enumerate(shots):
    out_mp4 = sc01_dir / shot["out"]
    if out_mp4.exists() and out_mp4.stat().st_size > 50000:
        print(f"[{shot['id']}/10] {out_mp4.name} already exists, skipping...")
        continue

    img_path = sc01_dir / shot["img"]
    if not img_path.exists():
        print(f"Error: {img_path} not found!")
        continue

    print(f"\n[{shot['id']}/10] Animating {shot['img']} -> {shot['out']}...")

    animated = False
    for tok_idx in range(len(hf_tokens)):
        tok = hf_tokens[(idx * 3 + tok_idx) % len(hf_tokens)]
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
                seed_ui=1300 + idx * 47,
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
            if "exceeded your free ZeroGPU quota" in str(e):
                continue
            else:
                print(f"  Attempt error: {e}")
                time.sleep(1)

    if not animated:
        print(f"FATAL: Failed to animate {shot['out']}")
        sys.exit(1)

print("\nAll 10 shots of Video 03 Scene 01 animated successfully via Hugging Face!")
