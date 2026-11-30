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

sc06_dir = Path("/home/user/production_vault/video_04_abyss_trench/scene_06")

shots = [
    {
        "id": 1,
        "img": "shot_01_sub_breaching_ocean_surface.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Submarine breaks through surface into bright daylight, exploding in white foamy ocean spray",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_ship_cranes_hoisting_sub.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Giant steel crane cables lift the dripping submarine steadily upward onto the wet ship deck",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_cockpit_hatch_opening_daylight.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Round hatch swings open smoothly, warm golden sunlight flooding the pilots faces as they look up",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_tarek_salma_fresh_air_deck.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Two scientists stand together at the ship railing, smiling in peaceful relief as wind blows their hair",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_holding_quantum_data_drive.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Camera pushes slowly onto rugged metal memory drive in hand, cyan indicator light glowing softly",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_pacific_horizon_sunrise_awe.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Gentle ocean waves roll toward glowing golden dawn horizon, sunbeams reflecting across the surface",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_ancient_civilization_ruins_vision.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Ancient futuristic towers rise majestically above calm prehistoric sea in warm morning sunlight",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_earth_in_space_shielded.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "Planet Earth rotates serenely in space, a subtle glowing blue magnetic shield barrier surrounding it",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_interactive_question_curiosity.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Presenter smiles engagingly directly into camera, gesturing warmly with open hands in atmospheric study",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_subscribe_bell_community_outro.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Glowing bell icon pulses softly with cyan light ripples, elegant smooth cinematic outro motion",
        "duration": 5.4
    }
]

neg_prompt = "worst quality, blurry, jittery, warped face, bad anatomy, duplicate limbs, text glitch, watermark"

for idx, shot in enumerate(shots):
    out_mp4 = sc06_dir / shot["out"]
    if out_mp4.exists() and out_mp4.stat().st_size > 50000:
        print(f"[{shot['id']}/10] {out_mp4.name} already exists, skipping...")
        continue

    img_path = sc06_dir / shot["img"]
    if not img_path.exists():
        print(f"Error: {img_path} not found!")
        continue

    print(f"\n[{shot['id']}/10] Animating {shot['img']} -> {shot['out']}...")

    animated = False
    for tok_idx in range(len(hf_tokens)):
        tok = hf_tokens[(idx * 4 + tok_idx) % len(hf_tokens)]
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
                seed_ui=7700 + idx * 51,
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

print("\nAll 10 shots of Video 04 Scene 06 animated successfully via Hugging Face!")
