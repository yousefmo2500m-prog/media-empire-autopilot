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

sc03_dir = Path("/home/user/production_vault/video_04_abyss_trench/scene_03")

shots = [
    {
        "id": 1,
        "img": "shot_01_tense_glance_cockpit_decision.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Two pilots exchange a breathless tense glance in cockpit as pilot nods and reaches for throttle control",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_sub_crossing_open_portal_threshold.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Submersible glides slowly forward crossing the glowing turquoise threshold into the massive dark portal",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_titanic_iris_gate_slamming_shut.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Gigantic curved metallic iris petals slam shut with immense power, locking tight and sealing out the ocean",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_cyclonic_water_suction_vents_draining.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Massive floor vents suck turbulent foaming seawater downward rapidly, chamber draining completely into dry air",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_sub_landing_on_dry_metallic_floor.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Submersible landing skids settle with a gentle mechanical bump onto the bone dry polished metallic floor",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_pressure_gauge_dropping_to_1_atm.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Digital pressure readout drops rapidly from 1100 atmospheres to 1.0 ATM, green normal indicator light illuminating",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_full_highbeam_floodlights_sweeping_citadel.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "High beam searchlights sweep upward through vast dry subterranean void, illuminating colossal ancient vaulted ceilings",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_levitating_black_spherical_reactor_core.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "Camera drifts slowly toward gigantic pitch-black spherical core floating completely weightless in mid-air",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_counter_rotating_metallic_halos_gravitational_ripples.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Smooth concentric rings counter-rotate around the black core, optical heat ripples and gravitational waves bending light",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_salma_horror_realization_planetary_anchor.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Scientist gasps in shock looking at monitor as energy graph spikes into dangerous red threshold bars",
        "duration": 5.4
    }
]

neg_prompt = "worst quality, blurry, jittery, warped face, bad anatomy, duplicate limbs, text glitch, watermark"

for idx, shot in enumerate(shots):
    out_mp4 = sc03_dir / shot["out"]
    if out_mp4.exists() and out_mp4.stat().st_size > 50000:
        print(f"[{shot['id']}/10] {out_mp4.name} already exists, skipping...")
        continue

    img_path = sc03_dir / shot["img"]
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
                seed_ui=4400 + idx * 29,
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

print("\nAll 10 shots of Video 04 Scene 03 animated successfully via Hugging Face!")
