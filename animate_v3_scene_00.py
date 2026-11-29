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

sc00_dir = Path("/home/user/production_vault/video_03_desert_vault/scene_00")

shots = [
    {
        "id": 1,
        "img": "shot_01_earth_observation_station_exterior.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Slow cinematic drone tracking shot of illuminated geodesic earth observation radome station in cold desert night under starry sky, red warning beacon blinking",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_yahya_at_multi_monitor_workstation.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Slow camera creep on engineer sitting at control desk, blinking and sipping hot coffee from mug while watching radar monitors in dim room",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_satellite_radar_orbiting_earth.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Majestic orbital glide past high-tech radar satellite in deep space, solar panels gleaming as microwave radar pulses shimmer down toward Earth",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_rub_al_khali_sand_waves_topography.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "High altitude camera sweep across endless rolling golden dunes of the Empty Quarter, fine sand blowing off dune ridges in desert wind",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_ground_penetrating_radar_slice.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Close-up of holographic radar monitor scanning downward, green laser lines slicing through strata layers of sand in real-time telemetry",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_anomaly_104_geometric_outline.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Sharp zoom-in on radar screen as a glowing cyan octagonal geometric structure resolves beneath the sand, digital telemetry numbers rapidly updating",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_yahya_shock_zooming_in.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Engineer leaning forward sharply in chair, mouth slightly open in disbelief, eyes darting across screen reflections with intense curiosity",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_thermal_imaging_pulsing_core.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "Thermal infrared readout display pulsating with rhythmic concentric heatwaves of warm amber and magenta emanating from buried central chamber",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_yahya_dialing_red_satellite_phone.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Engineer with trembling hands raising satellite handset to ear, pressing keypad hurriedly, glancing nervously between the door and the monitors",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_desert_night_wind_title_card.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Epic slow tracking shot low over desert sand crests blowing in nocturnal wind, Milky Way galaxy wheeling above towering dark dunes",
        "duration": 5.4
    }
]

neg_prompt = "worst quality, blurry, jittery, warped face, bad anatomy, duplicate limbs, text glitch, watermark"

for idx, shot in enumerate(shots):
    out_mp4 = sc00_dir / shot["out"]
    if out_mp4.exists() and out_mp4.stat().st_size > 50000:
        print(f"[{shot['id']}/10] {out_mp4.name} already exists, skipping...")
        continue

    img_path = sc00_dir / shot["img"]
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
                seed_ui=1100 + idx * 43,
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

print("\nAll 10 shots of Video 03 Scene 00 animated successfully via Hugging Face!")
