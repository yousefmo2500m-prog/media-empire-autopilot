import subprocess
from pathlib import Path
import sys
sys.path.insert(0, '/home/user/media-empire-autopilot')
import sound_studio

ffmpeg_bin = '/usr/local/bin/ffmpeg'
vault = Path('/home/user/production_vault/video_02_cosmic_signal')

def render_scene(scene_name, shot_count, ar_sec, en_sec, is_scene_00=False):
    sc_dir = vault / scene_name
    print(f"\nRendering {scene_name} (AR: {ar_sec:.1f}s, EN: {en_sec:.1f}s)...")

    # 1. ARABIC
    ar_shot_dur = ar_sec / shot_count
    ar_clips = []
    for i in range(1, shot_count + 1):
        if is_scene_00 and i == shot_count:
            in_mp4 = sc_dir / "shot_08_ar_animated.mp4"
        else:
            in_mp4 = sc_dir / f"shot_{i:02d}_animated.mp4"
        
        out_clip = f"/tmp/{scene_name}_ar_shot_{i:02d}.mp4"
        # Forward + reverse for continuous motion
        filter_str = (
            f"[0:v]trim=0:5.3,setpts=PTS-STARTPTS[f1];"
            f"[0:v]trim=0.1:5.3,reverse,setpts=PTS-STARTPTS[r1];"
            f"[0:v]trim=0.1:5.3,setpts=PTS-STARTPTS[f2];"
            f"[f1][r1][f2]concat=n=3:v=1:a=0,trim=0:{ar_shot_dur:.2f},setpts=PTS-STARTPTS,scale=1280:720[out]"
        )
        subprocess.run([
            ffmpeg_bin, '-y', '-i', str(in_mp4),
            '-filter_complex', filter_str,
            '-map', '[out]',
            '-c:v', 'libx264', '-crf', '26', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-r', '30',
            '-loglevel', 'error', out_clip
        ], check=True)
        ar_clips.append(out_clip)

    concat_txt = f"/tmp/{scene_name}_ar_concat.txt"
    with open(concat_txt, "w") as f:
        for p in ar_clips:
            f.write(f"file '{p}'\n")

    temp_v = f"/tmp/{scene_name}_ar_v.mp4"
    subprocess.run([
        ffmpeg_bin, '-y', '-f', 'concat', '-safe', '0', '-i', concat_txt,
        '-c', 'copy', '-loglevel', 'error', temp_v
    ], check=True)

    # Master audio
    raw_audio = sc_dir / f"{scene_name}_audio_ar.mp3"
    master_audio = f"/tmp/{scene_name}_ar_audio.mp3"
    tension_wav = f"/tmp/tension_{scene_name}_ar.wav"
    sound_studio._build_psychological_tension_bed(tension_wav, duration_sec=ar_sec + 5)

    subprocess.run([
        ffmpeg_bin, '-y',
        '-i', str(raw_audio),
        '-stream_loop', '-1', '-i', tension_wav,
        '-filter_complex',
        '[0:a]acompressor=threshold=-16dB:ratio=2.8:attack=5:release=60,loudnorm=I=-16:TP=-1.5:LRA=9[v];'
        f'[1:a]volume=0.07,afade=t=out:st={ar_sec-3:.1f}:d=2.0[bg];'
        '[v][bg]amix=inputs=2:duration=first:dropout_transition=2[out]',
        '-map', '[out]',
        '-ar', '44100', '-ac', '2', '-c:a', 'libmp3lame', '-b:a', '128k',
        '-loglevel', 'error', master_audio
    ], check=True)

    # Final real physical MP4 file directly in production_vault
    final_ar = sc_dir / f"{scene_name}_complete_cinematic_ar.mp4"
    subprocess.run([
        ffmpeg_bin, '-y',
        '-i', temp_v,
        '-i', master_audio,
        '-map', '0:v:0', '-map', '1:a:0',
        '-c:v', 'libx264', '-crf', '26', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '128k',
        '-t', f"{ar_sec:.2f}",
        '-loglevel', 'error', str(final_ar)
    ], check=True)
    print(f"  ✓ AR Final: {final_ar.name} ({final_ar.stat().st_size / (1024*1024):.2f} MB)")

    # 2. ENGLISH
    en_shot_dur = en_sec / shot_count
    en_clips = []
    for i in range(1, shot_count + 1):
        if is_scene_00 and i == shot_count:
            in_mp4 = sc_dir / "shot_08_en_animated.mp4"
        else:
            in_mp4 = sc_dir / f"shot_{i:02d}_animated.mp4"
        
        out_clip = f"/tmp/{scene_name}_en_shot_{i:02d}.mp4"
        filter_str = (
            f"[0:v]trim=0:5.3,setpts=PTS-STARTPTS[f1];"
            f"[0:v]trim=0.1:5.3,reverse,setpts=PTS-STARTPTS[r1];"
            f"[0:v]trim=0.1:5.3,setpts=PTS-STARTPTS[f2];"
            f"[f1][r1][f2]concat=n=3:v=1:a=0,trim=0:{en_shot_dur:.2f},setpts=PTS-STARTPTS,scale=1280:720[out]"
        )
        subprocess.run([
            ffmpeg_bin, '-y', '-i', str(in_mp4),
            '-filter_complex', filter_str,
            '-map', '[out]',
            '-c:v', 'libx264', '-crf', '26', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-r', '30',
            '-loglevel', 'error', out_clip
        ], check=True)
        en_clips.append(out_clip)

    concat_en_txt = f"/tmp/{scene_name}_en_concat.txt"
    with open(concat_en_txt, "w") as f:
        for p in en_clips:
            f.write(f"file '{p}'\n")

    temp_en_v = f"/tmp/{scene_name}_en_v.mp4"
    subprocess.run([
        ffmpeg_bin, '-y', '-f', 'concat', '-safe', '0', '-i', concat_en_txt,
        '-c', 'copy', '-loglevel', 'error', temp_en_v
    ], check=True)

    raw_audio_en = sc_dir / f"{scene_name}_audio_en.mp3"
    master_audio_en = f"/tmp/{scene_name}_en_audio.mp3"
    tension_en_wav = f"/tmp/tension_{scene_name}_en.wav"
    sound_studio._build_psychological_tension_bed(tension_en_wav, duration_sec=en_sec + 5)

    subprocess.run([
        ffmpeg_bin, '-y',
        '-i', str(raw_audio_en),
        '-stream_loop', '-1', '-i', tension_en_wav,
        '-filter_complex',
        '[0:a]acompressor=threshold=-16dB:ratio=2.8:attack=5:release=60,loudnorm=I=-16:TP=-1.5:LRA=9[v];'
        f'[1:a]volume=0.07,afade=t=out:st={en_sec-3:.1f}:d=2.0[bg];'
        '[v][bg]amix=inputs=2:duration=first:dropout_transition=2[out]',
        '-map', '[out]',
        '-ar', '44100', '-ac', '2', '-c:a', 'libmp3lame', '-b:a', '128k',
        '-loglevel', 'error', master_audio_en
    ], check=True)

    final_en = sc_dir / f"{scene_name}_complete_cinematic_en.mp4"
    subprocess.run([
        ffmpeg_bin, '-y',
        '-i', temp_en_v,
        '-i', master_audio_en,
        '-map', '0:v:0', '-map', '1:a:0',
        '-c:v', 'libx264', '-crf', '26', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '128k',
        '-t', f"{en_sec:.2f}",
        '-loglevel', 'error', str(final_en)
    ], check=True)
    print(f"  ✓ EN Final: {final_en.name} ({final_en.stat().st_size / (1024*1024):.2f} MB)")

    # Clean tmp files
    for p in ar_clips + en_clips:
        Path(p).unlink(missing_ok=True)
    Path(temp_v).unlink(missing_ok=True)
    Path(temp_en_v).unlink(missing_ok=True)
    Path(concat_txt).unlink(missing_ok=True)
    Path(concat_en_txt).unlink(missing_ok=True)
    Path(master_audio).unlink(missing_ok=True)
    Path(master_audio_en).unlink(missing_ok=True)
    Path(tension_wav).unlink(missing_ok=True)
    Path(tension_en_wav).unlink(missing_ok=True)

# Render Scenes 00, 01, 02, 03
render_scene("scene_00", shot_count=8, ar_sec=61.3, en_sec=57.8, is_scene_00=True)
render_scene("scene_01", shot_count=6, ar_sec=66.0, en_sec=59.8)
render_scene("scene_02", shot_count=6, ar_sec=75.5, en_sec=63.8)
render_scene("scene_03", shot_count=6, ar_sec=71.0, en_sec=66.5)

print("\nAll 4 scenes rendered cleanly as physical files directly in production_vault!")
