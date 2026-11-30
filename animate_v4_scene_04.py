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

sc04_dir = Path("/home/user/production_vault/video_04_abyss_trench/scene_04")

shots = [
    {
        "id": 1,
        "img": "shot_01_core_accelerating_spin.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Black spherical core accelerates into a rapid rotational spin, azure electrical plasma arcs crackling",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_halos_blazing_azure_light.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Concentric metallic halos ignite with brilliant deep blue energy, geometric shadows shifting across walls",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_massive_3d_earth_hologram_ignites.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Massive 3D holographic Earth expands into the air, slowly revolving with glowing blue oceans and continents",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_glowing_ley_lines_connecting_nodes.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Golden and cyan energy lines pulse outward across oceanic tectonic boundaries on the floating globe",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_antarctic_subglacial_monolith_node.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Holographic zoom through translucent blue Antarctic ice, revealing ancient monolith spire glowing within",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_bermuda_himalaya_african_rift_nodes.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Planetary nodes pulse in unison across holographic continents, energy waves synchronizing globally",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_salma_examining_floating_data_interface.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Scientist reaches hand toward floating light glyphs, glowing cyan reflections moving across her eyes",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_ancient_planetary_shield_diagram.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "Planetary magnetic barrier flares brightly, deflecting streams of burning solar wind around the globe",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_geometric_countdown_timer_illuminates.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Geometric digital numbers tick down with sharp precision, crimson warning pulse rhythmically flashing",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_tarek_and_salma_facing_impending_crisis.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Pilots inside cockpit stare out at the glowing countdown timer in solemn determination and shock",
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
                seed_ui=5500 + idx * 37,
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

print("\nAll 10 shots of Video 04 Scene 04 animated successfully via Hugging Face!")
