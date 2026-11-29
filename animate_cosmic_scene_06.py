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

sc06_dir = Path("/home/user/production_vault/video_02_cosmic_signal/scene_06")

shots = [
    {
        "id": 1,
        "img": "shot_01_electrical_arcs_cavern_shaking.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Violent electric lightning arcs crackling across cavern stone ceiling, dust and gravel shaking loose and falling through the air, dramatic camera tracking",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_nour_screaming_warning.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Extreme close-up of desperate female geologist shouting warning through glowing liquid portal, tears streaming down her dusty cheek, hair fluttering in dimensional wind",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_nour_pressing_data_core.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Slow camera push as hands push an alien glowing crystalline cylinder through rippling silver liquid membrane, bright blue shockwaves dispersing outwards",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_cylinder_falling_cavern_floor.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Luminescent alien crystal cylinder falling and skittering across dark wet rocks on cavern ground, emitting pulsating concentric rings of cyan light",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_tarek_holding_harmonic_emitter.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Emotional camera push on astronomer Tarek turning metallic dial on harmonic transmitter device with trembling fingers, tears in his eyes, face lit by portal light",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_harmonic_frequency_counter_pulse.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Handheld emitter projecting high-energy coherent wave of turquoise soundwaves directly into the unstable liquid metal sphere, violent ripple distortion",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_sphere_imploding_blinding_white_flash.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Floating dimensional sphere violently collapsing inward into a singularity, then bursting into a blinding pure white flash of light flooding entire cavern",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_tarek_lying_unconscious_cavern_darkness.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "High angle slow overhead drift over astronomer lying unconscious on dark rocky cave floor, solitary flashlight beam illuminating drifting smoke beside glowing crystal",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_tarek_emerging_dawn_crater.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Medium shot of astronomer Dr. Tarek slowly stepping out from dark cave entrance into golden morning sunlight on desert mountain, wind blowing his jacket as he clutches the crystal",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_dish_array_sunrise_transmission.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Majestic slow cinematic crane shot over giant white radio telescope dishes rotating smoothly toward the golden sunrise horizon, subtle light ripples in sky",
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
                seed_ui=940 + idx * 37,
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

print("\nAll 10 shots of Scene 06 animated successfully via Hugging Face!")
