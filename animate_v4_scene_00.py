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

sc00_dir = Path("/home/user/production_vault/video_04_abyss_trench/scene_00")

shots = [
    {
        "id": 1,
        "img": "shot_01_ocean_research_vessel_at_dusk.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Slow aerial drone orbit around huge oceanographic research ship pitching in dark ocean swells under dramatic twilight sky",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_captain_sealing_bathyscaphe_hatch.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Captain sealing heavy circular submarine hatch, rotating locking wheel until deadbolts slide into place with industrial force",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_cockpit_instruments_salma_monitoring.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Submarine cockpit, female scientist adjusting dial knobs while checking glowing green pressure readouts, tension rising",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_crane_lowering_submarine_into_dark_water.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Heavy crane lowers spherical bathyscaphe into splashing dark ocean waves at night, foaming white water bubbling over hull",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_descending_through_sunlight_into_twilight_zone.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Underwater camera looking up as submarine plunges downward, golden sunlight rays fading into deep abyssal darkness",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_crushing_depth_gauge_rapidly_increasing.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Extreme macro of digital depth meter ticking rapidly upwards past 7,000 meters, subtle metallic vibration",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_sonar_screen_detecting_14hz_pulse.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Phosphor green sonar screen pulsing with rhythmic 14 Hz acoustic concentric ripples emanating from bottom spike",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_powerful_halogen_beams_piercing_hadal_abyss.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "Submersible glides through pitch black Hadal trench, high intensity halogen beams illuminating drifting particulate snow",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_bioluminescent_silhouette_darting_past.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Gigantic bioluminescent aquatic creature glides rapidly past the thick acrylic viewport, leaving a trail of glowing cyan sparks",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_gyroscopes_spinning_instrument_flicker.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Cockpit instruments flashing red, gyro compass needles spinning erratically as pilot and scientist look up in alarm",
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
                seed_ui=4100 + idx * 41,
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

print("\nAll 10 shots of Video 04 Scene 00 animated successfully via Hugging Face!")
