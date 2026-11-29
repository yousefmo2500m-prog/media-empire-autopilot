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

vault = Path("/home/user/production_vault/video_03_desert_vault")

shots = [
    # HOOK INTRO SHOTS
    {
        "id": "hook_01",
        "img": "hook_shot_01_satellite_scan_burning_desert.jpg",
        "out": "hook_shot_01_animated.mp4",
        "prompt": "Orbital satellite telemetry sweep over glowing orange dunes as digital scanning grid pulses across the desert",
        "duration": 5.4
    },
    {
        "id": "hook_02",
        "img": "hook_shot_02_radar_screen_subterranean_anomaly.jpg",
        "out": "hook_shot_02_animated.mp4",
        "prompt": "Camera pushes in on glowing holographic radar wireframe of underground geometric anomaly pulsing with green laser rings",
        "duration": 5.4
    },
    {
        "id": "hook_03",
        "img": "hook_shot_03_sandstorm_uncovering_black_monolith.jpg",
        "out": "hook_shot_03_animated.mp4",
        "prompt": "Violent desert sandstorm raging as colossal black obsidian monolith tower emerges from shifting sand dunes",
        "duration": 5.4
    },
    {
        "id": "hook_04",
        "img": "hook_shot_04_explorers_frozen_in_fear_hook.jpg",
        "out": "hook_shot_04_animated.mp4",
        "prompt": "Two explorers staring forward in headlights, sand blowing against their jackets, eyes darting in astonishment and fear",
        "duration": 5.4
    },
    # OUTRO SHOTS
    {
        "id": "outro_01",
        "img": "outro_shot_01_monolith_fading_beneath_sand.jpg",
        "out": "outro_shot_01_animated.mp4",
        "prompt": "Black stone monolith sinking smoothly into desert sand as winds quickly sweep golden dunes over the seams",
        "duration": 5.4
    },
    {
        "id": "outro_02",
        "img": "outro_shot_02_violet_signal_beam_into_deep_space.jpg",
        "out": "outro_shot_02_animated.mp4",
        "prompt": "Ethereal needle beam of violet light shooting vertically from desert sand straight up into deep starry outer space",
        "duration": 5.4
    },
    {
        "id": "outro_03",
        "img": "outro_shot_03_explorers_by_truck_staring_at_tablet.jpg",
        "out": "outro_shot_03_animated.mp4",
        "prompt": "Two explorers standing beside 4x4 expedition truck in desert night, looking down at glowing tablet screen in deep contemplation",
        "duration": 5.4
    },
    {
        "id": "outro_04",
        "img": "outro_shot_04_daftar_rawi_branding_and_comments_call.jpg",
        "out": "outro_shot_04_animated.mp4",
        "prompt": "Gentle camera glide across moonlit sand dunes under the Milky Way as glowing golden stardust particles drift in night breeze",
        "duration": 5.4
    }
]

neg_prompt = "worst quality, blurry, jittery, warped face, bad anatomy, duplicate limbs, text glitch, watermark"

for idx, shot in enumerate(shots):
    out_mp4 = vault / shot["out"]
    if out_mp4.exists() and out_mp4.stat().st_size > 50000:
        print(f"[{shot['id']}] {out_mp4.name} already exists, skipping...")
        continue

    img_path = vault / shot["img"]
    if not img_path.exists():
        print(f"Error: {img_path} not found!")
        continue

    print(f"\n[{shot['id']}] Animating {shot['img']} -> {shot['out']}...")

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
                seed_ui=3100 + idx * 37,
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

print("\nAll 8 Hook and Outro shots animated successfully via Hugging Face!")
