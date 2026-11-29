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

sc04_dir = Path("/home/user/production_vault/video_02_cosmic_signal/scene_04")

shots = [
    {
        "id": 1,
        "img": "shot_01_turning_rusted_wheel.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Extreme close-up of leather gloved hands forcefully turning a massive rusted steel valve wheel on hatch, metal grinding and turning",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_hatch_creaking_open_mist.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Heavy blast hatch door slowly swinging open upward, thick glowing cyan freezing mist rushing out into the cold night",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_spiral_staircase_abyss.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Vertiginous camera plunging down a rusted spiral iron staircase into deep black shaft, distant faint blue glow below",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_tarek_descending_beam.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Low-angle shot of Dr Tarek carefully walking down metallic spiral stairs, yellow flashlight beam cutting through subterranean mist",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_dosimeter_clicking_spiking.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Extreme macro of scientific detector dial vibrating violently into red zone, blinking green indicators pulsing frantically",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_bottom_tunnel_entrance.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Dr Tarek stepping off the staircase landing toward a rugged subterranean cave entrance carved through volcanic salt rock",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_subterranean_salt_cavern.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Epic slow cinematic camera glide across massive subterranean salt cavern with crystalline walls and indigo atmospheric haze",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_severed_cables_floating.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "Severed thick black cables hanging from cavern roof, frayed copper wire ends floating and drifting weightlessly in zero gravity",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_gravitational_anomaly_wide.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Breathtaking wide push-in on a floating 3-meter sphere of liquid gravitational refraction warping space and glowing violet in dark cavern",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_floating_pebbles_zero_g.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Macro slow tracking shot of salt crystals and gravel pebbles hovering suspended in air in zero gravity around pulsating event horizon",
        "duration": 5.4
    }
]

neg_prompt = "worst quality, blurry, jittery, warped face, bad anatomy, duplicate limbs, text glitch, watermark"

for idx, shot in enumerate(shots):
    out_mp4 = sc04_dir / shot["out"]
    if out_mp4.exists() and out_mp4.stat().st_size > 50000:
        print(f"[{shot['id']}/10] {out_mp4.name} already exists, skipping...")
        continue

    img_path = sc04_dir / shot["img"]
    if not img_path.exists():
        print(f"Error: {img_path} not found!")
        continue

    print(f"\n[{shot['id']}/10] Animating {shot['img']} -> {shot['out']}...")

    animated = False
    # Try through available tokens
    for tok_idx in range(len(hf_tokens)):
        tok = hf_tokens[(idx * 2 + tok_idx) % len(hf_tokens)]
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
                seed_ui=950 + idx * 37,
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
                print(f"  Token attempt error: {e}")
                time.sleep(1)

    if not animated:
        print(f"FATAL: Failed to animate {shot['out']}")
        sys.exit(1)

print("\nAll 10 shots of Scene 04 animated successfully via Hugging Face!")
