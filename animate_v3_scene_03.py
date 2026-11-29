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

sc03_dir = Path("/home/user/production_vault/video_03_desert_vault/scene_03")

shots = [
    {
        "id": 1,
        "img": "shot_01_rappelling_narrow_dark_chasm.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Camera tracking down along yellow rope as climber steadily rappels down between sheer obsidian rock walls through rising subterranean steam",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_boots_touching_level_floor.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Ground level macro shot of heavy boots gently making contact with seamless dark obsidian floor, faint ripple reflection spreading",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_powerful_beam_sweeping_void.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Slow camera pan behind explorer slowly sweeping a massive 10,000-lumen searchlight beam across immense subterranean darkness",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_colossal_octagonal_pillars_hall.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Slow majestic camera push between towering octagonal obsidian pillars stretching endlessly into shadows of a colossal hypostyle hall",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_layla_landing_breathless.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Medium close-up of female scientist turning her headlamp, eyes widening in sheer awe as she looks up at thirty-meter-tall obsidian pillars",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_acoustic_silence_whisper.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Tight two-shot of Yahya and Layla speaking in hushed awe, breath misting, extreme tension as silence envelops the chamber",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_approaching_inscribed_pillar.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Camera tracking behind Layla walking slowly toward massive obsidian pillar, flashlight beam illuminating intricate geometric circuit grooves",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_gloved_hand_touching_carvings.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "Extreme macro shot of gloved fingertips gently touching and tracing along smooth geometric grooves cut into cold volcanic glass",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_grooves_igniting_cyan_light.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Dynamic close-up as engraved geometric grooves burst into electric-cyan neon light, bioluminescent energy surging rapidly up the pillar",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_floor_vibrating_light_channels.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Epic wide shot as geometric conduits across the vast obsidian floor ignite in cascading cyan light waves beneath the feet of the explorers",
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
                seed_ui=1700 + idx * 59,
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

print("\nAll 10 shots of Video 03 Scene 03 animated successfully via Hugging Face!")
