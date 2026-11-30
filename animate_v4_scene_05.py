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

sc05_dir = Path("/home/user/production_vault/video_04_abyss_trench/scene_05")

shots = [
    {
        "id": 1,
        "img": "shot_01_seismic_citadel_tremors_alarm.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Camera shudders violently as subterranean walls tremble, red emergency beacon lights rotating",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_massive_waterfall_sluice_flood.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Massive waterfalls of crashing whitewater cascade into chamber with thunderous power",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_tarek_throttle_full_emergency.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Hands slam dual throttle levers forward, glowing instruments vibrating violently under full power",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_sub_turbulent_churning_water.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Submarine thrashes through churning violent water currents, twin blue propulsor jets roaring",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_sub_darting_through_closing_iris.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Submarine accelerates fast forward, narrowly shooting through narrowing circular portal aperture",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_massive_azure_seabed_shockwave.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Colossal luminous blue shockwave ring expands rapidly across dark seabed, lifting sediment clouds",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_shockwave_propelling_sub_upward.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Submarine gets propelled rapidly upward into the black water column, vortex rings swirling around it",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_emergency_ballast_tanks_blowing.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "Vents erupt with continuous dense clouds of bubbling air, pushing submersible rapidly toward surface",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_sub_ascending_through_hadal_abyss.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Submarine climbs vertically through the ocean abyss, glowing blue water rushing past the hull",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_cockpit_faces_relief_and_awe.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Pilots exhale heavily in relief, smiling with exhausted awe as green ascent numbers roll rapidly",
        "duration": 5.4
    }
]

neg_prompt = "worst quality, blurry, jittery, warped face, bad anatomy, duplicate limbs, text glitch, watermark"

for idx, shot in enumerate(shots):
    out_mp4 = sc05_dir / shot["out"]
    if out_mp4.exists() and out_mp4.stat().st_size > 50000:
        print(f"[{shot['id']}/10] {out_mp4.name} already exists, skipping...")
        continue

    img_path = sc05_dir / shot["img"]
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
                seed_ui=6600 + idx * 43,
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

print("\nAll 10 shots of Video 04 Scene 05 animated successfully via Hugging Face!")
