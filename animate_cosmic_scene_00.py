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

scene_dir = Path("/home/user/production_vault/video_02_cosmic_signal/scene_00")

shots = [
    {
        "id": 1,
        "img": "shot_01_atacama_observatory_night.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Cinematic slow wide aerial drift over colossal radio telescope dishes under sparkling Milky Way galaxy, stars twinkling gently in deep night",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_dish_pointing_void.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Slow dramatic upward tilt of massive white radio antenna dish aiming toward pitch black deep space void, starry sky rotating subtly",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_control_room_screens.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Slow camera glide through dark observatory control room, glowing computer monitors pulsating with radio waves and star charts",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_red_alert_siren.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "Emergency red alert lights spinning and flashing in dark observatory, warning sirens flashing red across monitors and consoles",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_waveform_voice_cleaning.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Green oscilloscope cathode ray screen, chaotic electronic noise waveform smoothly settling into coherent human vocal sound waves",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_astronomer_shock_headphones.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Astronomer in studio headphones trembling in cold shock, pupils dilated, colorful monitor reflections shivering across his glasses",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_deep_space_bootes_void.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Cinematic cosmic camera push into the Boötes Void, immense black abyss ringed with glowing violet dust tendrils and distant spiral galaxies",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_title_card_ar.jpg",
        "out": "shot_08_ar_animated.mp4",
        "prompt": "Slow epic camera push-in on 3D glowing gold typography 'إشارة من المجهول - دفتر راوي', stardust and violet nebula particles gently swirling",
        "duration": 5.5
    },
    {
        "id": 9,
        "img": "shot_08_title_card_en.jpg",
        "out": "shot_08_en_animated.mp4",
        "prompt": "Slow epic camera push-in on 3D glowing gold typography 'THE PHANTOM TRANSMISSION - VELVET TALES', stardust and violet nebula particles gently swirling",
        "duration": 5.5
    }
]

neg_prompt = "worst quality, blurry, jittery, warped face, bad anatomy, duplicate limbs, text glitch, watermark"

for idx, shot in enumerate(shots):
    out_mp4 = scene_dir / shot["out"]
    if out_mp4.exists() and out_mp4.stat().st_size > 50000:
        print(f"[{shot['id']}/9] {out_mp4.name} already exists, skipping...")
        continue

    img_path = scene_dir / shot["img"]
    if not img_path.exists():
        print(f"Error: {img_path} not found!")
        continue

    print(f"\n[{shot['id']}/9] Animating {shot['img']} -> {shot['out']}...")
    tok = hf_tokens[(idx + 4) % len(hf_tokens)]

    animated = False
    for attempt in range(4):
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
                seed_ui=880 + idx * 31,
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
            print(f"  Attempt {attempt+1} error: {e}")
            tok = hf_tokens[(idx + attempt + 8) % len(hf_tokens)]
            time.sleep(3)

    if not animated:
        print(f"FATAL: Failed to animate {shot['out']}")
        sys.exit(1)

print("\nAll shots of Cosmic Mystery Scene 00 animated successfully via Hugging Face!")
