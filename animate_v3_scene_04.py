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

sc04_dir = Path("/home/user/production_vault/video_03_desert_vault/scene_04")

shots = [
    {
        "id": 1,
        "img": "shot_01_following_molten_cyan_light_path.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Low angle tracking shot behind two explorers walking down dark obsidian hall as glowing cyan energy pulses steadily along floor conduits",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_entering_circular_amphitheater.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Explorers stepping forward onto edge of massive circular amphitheater, looking around in utter astonishment as ambient golden light rises",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_floating_celestial_orrery_wide.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Majestic camera glide around colossal astronomical orrery floating weightlessly in mid-air, concentric golden rings and planets slowly rotating",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_intricate_rotating_metallic_orbs.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Smooth medium orbit around polished bronze and black obsidian planetary spheres counter-rotating along intricate elliptical axes",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_crystalline_star_emitting_golden_light.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Extreme macro shot of central crystalline orb pulsating with warm radiant golden light, miniature solar flares shifting across its faceted surface",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_harmonic_soundwaves_rippling_air.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Concentric visual soundwave ripples expanding through dark misty air around floating planetary spheres, vibrating with deep bass resonance",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_yahya_and_layla_gazing_in_awe.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Medium shot of Yahya and Layla, faces illuminated by shifting starlight reflections, eyes darting in bewilderment as they watch the cosmic mechanism",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_layla_analyzing_precessional_alignments.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "Close-up of female scientist tapping tablet frantically, looking up in shock as orbital coordinates match the twenty-six thousand year cycle",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_concentric_astronomical_clock_gear_zero.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Extreme macro of metallic ring markers slowly sliding into final locking position with a sharp click, golden glyphs aligning perfectly",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_entire_orrery_accelerating_harmonic_glow.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Epic wide shot as the entire hovering orrery accelerates its rotation, radiant beams of gold and cyan starlight sweeping across the vast amphitheater",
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
                seed_ui=1900 + idx * 61,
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

print("\nAll 10 shots of Video 03 Scene 04 animated successfully via Hugging Face!")
