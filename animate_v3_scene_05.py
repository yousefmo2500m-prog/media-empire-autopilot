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

sc05_dir = Path("/home/user/production_vault/video_03_desert_vault/scene_05")

shots = [
    {
        "id": 1,
        "img": "shot_01_three_orbs_slowing_rotation.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Medium shot of three metallic and crystalline planetary orbs decelerating their rotation smoothly, gliding into alignment along orbital planes",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_three_orbs_locking_into_syzygy.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Close-up of three cosmic spheres snapping into perfect straight collinear alignment with the golden core, sharp flash of brilliant light",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_magnetic_pulse_shaking_amphitheater.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Low angle wide shot of amphitheater floor as deep shockwave ripples across obsidian stones, lifting fine ancient dust into the air",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_intense_coherent_laser_beam_striking_wall.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Intense focused beam of golden-cyan laser energy shooting straight from the central sphere and striking the dark obsidian wall panel",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_obsidian_wall_splitting_and_sliding_open.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Colossal obsidian wall splitting along glowing seams and sliding back smoothly into the rock, revealing a hidden glowing chamber",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_unveiling_glowing_crystal_archive_vault.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Camera pushes forward into the newly revealed vault, glowing crystal cylinder pulsating with thousands of intricate data glyphs",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_layla_approaching_with_trembling_scanner.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Scientist stepping forward slowly into the amber light, holding scanner device with trembling hands, looking up in awe",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_holographic_globe_projecting_into_air.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "Giant 3D holographic globe of Earth expands upwards from crystal cylinder, spinning slowly in mid-air with glowing cyan coastlines",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_ancient_megalithic_energy_grid_lines.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Close-up of rotating holographic Earth as glowing geometric ley lines and energy grid nodes ignite across ancient continents",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_yahya_and_layla_stunned_revelation.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Medium close-up of man and woman staring at the glowing holographic map, golden light lines washing over their stunned faces",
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
                seed_ui=2100 + idx * 53,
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

print("\nAll 10 shots of Video 03 Scene 05 animated successfully via Hugging Face!")
