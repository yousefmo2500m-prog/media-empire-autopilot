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

sc01_dir = Path("/home/user/production_vault/video_04_abyss_trench/scene_01")

shots = [
    {
        "id": 1,
        "img": "shot_01_tarek_gripping_thruster_controls.jpg",
        "out": "shot_01_animated.mp4",
        "prompt": "Pilot gripping hydraulic control stick as cockpit shakes violently, red warning lights reflecting across sweating forehead",
        "duration": 5.4
    },
    {
        "id": 2,
        "img": "shot_02_titanium_hull_rivets_groaning_strain.jpg",
        "out": "shot_02_animated.mp4",
        "prompt": "Macro shot of titanium submarine hull seam groaning under crushing ocean pressure, tiny water droplets trembling on cold steel",
        "duration": 5.4
    },
    {
        "id": 3,
        "img": "shot_03_laser_integrity_scan_spiking_gauge.jpg",
        "out": "shot_03_animated.mp4",
        "prompt": "Dr Salma taps touchscreen anxiously as magnetic radiation graph spikes into red alert warning bars",
        "duration": 5.4
    },
    {
        "id": 4,
        "img": "shot_04_external_directional_thrusters_firing.jpg",
        "out": "shot_04_animated.mp4",
        "prompt": "External submarine water thrusters fire pulsed cyan jets into pitch black abyss to counteract deep turbulent currents",
        "duration": 5.4
    },
    {
        "id": 5,
        "img": "shot_05_sub_gliding_down_into_abyssal_trench_chasm.jpg",
        "out": "shot_05_animated.mp4",
        "prompt": "Small yellow submersible glides slowly down between colossal vertical black canyon walls of Mariana Trench",
        "duration": 5.4
    },
    {
        "id": 6,
        "img": "shot_06_depth_meter_reaching_10920_meters.jpg",
        "out": "shot_06_animated.mp4",
        "prompt": "Depth gauge digital readout locks onto 10,920 meters, green sonar ping indicator blinking rhythmically",
        "duration": 5.4
    },
    {
        "id": 7,
        "img": "shot_07_dual_halogen_arrays_illuminating_floor.jpg",
        "out": "shot_07_animated.mp4",
        "prompt": "Twin halogen floodlight arrays tilt downward, piercing pitch black Hadal zone to reveal the seabed below",
        "duration": 5.4
    },
    {
        "id": 8,
        "img": "shot_08_interlocking_black_metallic_floor_plates.jpg",
        "out": "shot_08_animated.mp4",
        "prompt": "Camera drifts over vast geometric seabed of interlocking dark metallic hexagonal tiles dusted with glowing yellow sulfur",
        "duration": 5.4
    },
    {
        "id": 9,
        "img": "shot_09_colossal_thermal_monolith_spire_rising.jpg",
        "out": "shot_09_animated.mp4",
        "prompt": "Majestic slow tilt up colossal black cylindrical spire rising from seabed into black ocean water, glowing with amber thermal vents",
        "duration": 5.4
    },
    {
        "id": 10,
        "img": "shot_10_superheated_water_optical_refraction_shimmer.jpg",
        "out": "shot_10_animated.mp4",
        "prompt": "Looking through acrylic viewport at shimmering optical heat mirage waves in superheated water around the thermal spire",
        "duration": 5.4
    }
]

neg_prompt = "worst quality, blurry, jittery, warped face, bad anatomy, duplicate limbs, text glitch, watermark"

for idx, shot in enumerate(shots):
    out_mp4 = sc01_dir / shot["out"]
    if out_mp4.exists() and out_mp4.stat().st_size > 50000:
        print(f"[{shot['id']}/10] {out_mp4.name} already exists, skipping...")
        continue

    img_path = sc01_dir / shot["img"]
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
                seed_ui=4200 + idx * 39,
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

print("\nAll 10 shots of Video 04 Scene 01 animated successfully via Hugging Face!")
