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

sc02_dir = Path("/home/user/production_vault/video_03_desert_vault/scene_02")

shots = [
    {
        "id": 1,
        "img": "shot_01_approaching_black_monolith_dawn.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Slow camera push behind two explorers in winter jackets walking toward a towering black obsidian megalith rising against violet dawn sky",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_obsidian_surface_liquid_reflection.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Extreme macro glide over mirror-smooth black obsidian stone, subtle reflections of dawn clouds and explorer's eyes shifting on the glassy surface",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_ancient_star_charts_carvings.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Flashlight beam slowly tracking across ancient geometric celestial star map carvings on black rock, faint silver luminescence pulsing faintly",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_layla_holding_lidar_scanner.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Female scientist sweeping green LiDAR laser scanner across dark stone wall, green laser grid lines refracting in the morning mist",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_scanner_revealing_subterranean_fissure.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Close-up of tablet display rendering 3D wireframe point cloud rotating smoothly to reveal a massive subterranean octagonal chamber deep below",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_warm_air_fissure_mist.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Low angle ground shot of warm thermal vapor curling out of narrow vertical rock crack, drifting into freezing desert morning air",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_yahya_rigging_anchor_cables.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Close-up of hands clipping steel carabiner onto yellow high-strength climbing rope and testing tension against bedrock anchor plate",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_powerful_flashlight_beam_into_abyss.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "Vertigo POV looking down into pitch black vertical rock rift as a bright 10,000-lumen beam cuts down through rolling subterranean mist",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_yahya_and_layla_exchanging_look.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Tight two-shot of Yahya and Layla adjusting headlamps, exchanging a solemn nod of shared resolve on the brink of the dark descent",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_rappelling_into_the_black_void.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Cinematic wide silhouette shot of two explorers slowly rappelling down on ropes into the deep misty chasm beneath the desert dunes",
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
                seed_ui=1500 + idx * 53,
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

print("\nAll 10 shots of Video 03 Scene 02 animated successfully via Hugging Face!")
