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

sc02_dir = Path("/home/user/production_vault/video_04_abyss_trench/scene_02")

shots = [
    {
        "id": 1,
        "img": "shot_01_sub_maneuvering_close_to_spire.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Research submarine maneuvers slowly forward within meters of the dark metallic spire, dual halogen headlights illuminating the smooth alloy",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_temperature_gauge_reading_340c.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Submarine thermal monitor displaying 340 degrees Celsius, optical heat refraction waves rippling through viewport glass",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_hydraulic_robotic_arm_extending.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Mechanical robotic arm extends smoothly forward into dark ocean water, hydraulic pistons gleaming under spotlights",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_robotic_claw_touching_monolith_alloy.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Titanium pincer claw touches the black monolith metal, brilliant electric cyan arc of energy sparks across the metal surface",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_cockpit_monitors_static_interference.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Cockpit video monitors glitch with digital static lines and cyan noise, pilot shields his eyes in reaction to flash",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_colossal_circular_iris_airlock_unsealing.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Gargantuan 15-meter circular mechanical iris door unseals, interlocking curved metallic petals sliding back smoothly into the wall",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_luminous_turquoise_astronomical_glyphs.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Carved geometric astronomical glyphs ignite with cold turquoise luminescence, glowing brightly along the circular portal border",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_orion_constellation_and_planetary_syzygy.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "Macro shot of luminous blue astronomical glyphs showing the three stars of Orion and planetary orbits pulsing with soft light",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_sub_sonar_detecting_dry_air_chamber.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Close-up of Dr Salma staring at 3D holographic wireframe scan revealing an immense air-filled dry chamber behind the gate",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_tarek_and_salma_jaw_dropped_in_awe.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Two scientists in cockpit staring out through viewport, vibrant turquoise starlight washing over their stunned, awestruck faces",
        "duration": 5.4
    }
]

neg_prompt = "worst quality, blurry, jittery, warped face, bad anatomy, duplicate limbs, text glitch, watermark"

for idx, shot in enumerate(shots):
    out_mp4 = sc02_dir / shot["out"]
    if out_mp4.exists() and out_mp4.stat().st_size > 50000:
        print(f"[{shot['id']}/10] {out_mp4.name} already exists, skipping...")
        continue

    img_path = sc02_dir / shot["img"]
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
                seed_ui=4300 + idx * 31,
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

print("\nAll 10 shots of Video 04 Scene 02 animated successfully via Hugging Face!")
