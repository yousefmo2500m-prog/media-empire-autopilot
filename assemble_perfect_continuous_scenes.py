import subprocess
from pathlib import Path
import sys
sys.path.insert(0, '/home/user/media-empire-autopilot')
import sound_studio

ffmpeg_bin = '/home/user/bin/ffmpeg'

def assemble_continuous_scene(scene_dir, shot_count, ar_total_sec, en_total_sec, ar_raw_audio, en_raw_audio, out_ar_name, out_en_name):
    print(f"\n==========================================")
    print(f"Assembling Continuous Scene: {scene_dir.name}")
    print(f"Target Durations: AR={ar_total_sec:.1f}s | EN={en_total_sec:.1f}s")
    print(f"==========================================")

    ar_shot_dur = ar_total_sec / shot_count
    en_shot_dur = en_total_sec / shot_count

    # 1. ARABIC ASSEMBLY
    print(f"Processing {shot_count} shots for ARABIC (dur: {ar_shot_dur:.2f}s each)...")
    ar_clips = []
    for i in range(1, shot_count + 1):
        in_mp4 = scene_dir / f"shot_{i:02d}_animated.mp4"
        out_clip = scene_dir / f"shot_{i:02d}_ar_cont.mp4"
        
        # Build continuous bidirectional motion
        # Forward for half duration, reverse for other half
        fwd_t = ar_shot_dur / 2.0
        # Source video is 5.37s, loop if needed or bidirectional
        # We trim 0 to min(5.3, fwd_t) and reverse min(5.3, fwd_t)
        filter_str = (
            f"[0:v]trim=0:5.3,setpts=PTS-STARTPTS[f1];"
            f"[0:v]trim=0.1:5.3,reverse,setpts=PTS-STARTPTS[r1];"
            f"[f1][r1]concat=n=2:v=1:a=0,tpad=stop_mode=clone:stop_duration=5.0,trim=0:{ar_shot_dur:.2f},setpts=PTS-STARTPTS,scale=1280:720[out]"
        )
        subprocess.run([
            ffmpeg_bin, '-y', '-i', str(in_mp4),
            '-filter_complex', filter_str,
            '-map', '[out]',
            '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30',
            '-loglevel', 'error', str(out_clip)
        ], check=True)
        ar_clips.append(out_clip)

    concat_ar = scene_dir / "concat_ar_cont.txt"
    with open(concat_ar, "w") as f:
        for p in ar_clips:
            f.write(f"file '{p.resolve()}'\n")

    temp_ar_v = scene_dir / "temp_ar_cont_v.mp4"
    subprocess.run([
        ffmpeg_bin, '-y', '-f', 'concat', '-safe', '0', '-i', str(concat_ar),
        '-c:v', 'copy', '-loglevel', 'error', str(temp_ar_v)
    ], check=True)

    # Master Arabic Audio with tension bed
    master_ar_audio = scene_dir / f"{out_ar_name}_audio.mp3"
    tension_wav = f"/tmp/tension_{scene_dir.name}_ar.wav"
    sound_studio._build_psychological_tension_bed(tension_wav, duration_sec=ar_total_sec + 5)

    subprocess.run([
        ffmpeg_bin, '-y',
        '-i', str(ar_raw_audio),
        '-stream_loop', '-1', '-i', tension_wav,
        '-filter_complex',
        '[0:a]acompressor=threshold=-16dB:ratio=2.8:attack=5:release=60,loudnorm=I=-16:TP=-1.5:LRA=9[v];'
        f'[1:a]volume=0.07,afade=t=out:st={ar_total_sec-3:.1f}:d=2.0[bg];'
        '[v][bg]amix=inputs=2:duration=first:dropout_transition=2[out]',
        '-map', '[out]',
        '-ar', '44100', '-ac', '2', '-c:a', 'libmp3lame', '-b:a', '192k',
        '-loglevel', 'error', str(master_ar_audio)
    ], check=True)

    final_ar = scene_dir / f"{out_ar_name}.mp4"
    subprocess.run([
        ffmpeg_bin, '-y',
        '-i', str(temp_ar_v),
        '-i', str(master_ar_audio),
        '-map', '0:v:0', '-map', '1:a:0',
        '-c:v', 'libx264', '-crf', '22', '-preset', 'fast', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '160k',
        '-t', f"{ar_total_sec:.2f}",
        '-loglevel', 'error', str(final_ar)
    ], check=True)
    print(f"  ✓ Arabic Final: {final_ar.name} ({final_ar.stat().st_size / (1024*1024):.2f} MB)")

    # 2. ENGLISH ASSEMBLY
    print(f"Processing {shot_count} shots for ENGLISH (dur: {en_shot_dur:.2f}s each)...")
    en_clips = []
    for i in range(1, shot_count + 1):
        in_mp4 = scene_dir / f"shot_{i:02d}_animated.mp4"
        out_clip = scene_dir / f"shot_{i:02d}_en_cont.mp4"
        
        filter_str = (
            f"[0:v]trim=0:5.3,setpts=PTS-STARTPTS[f1];"
            f"[0:v]trim=0.1:5.3,reverse,setpts=PTS-STARTPTS[r1];"
            f"[f1][r1]concat=n=2:v=1:a=0,tpad=stop_mode=clone:stop_duration=5.0,trim=0:{en_shot_dur:.2f},setpts=PTS-STARTPTS,scale=1280:720[out]"
        )
        subprocess.run([
            ffmpeg_bin, '-y', '-i', str(in_mp4),
            '-filter_complex', filter_str,
            '-map', '[out]',
            '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30',
            '-loglevel', 'error', str(out_clip)
        ], check=True)
        en_clips.append(out_clip)

    concat_en = scene_dir / "concat_en_cont.txt"
    with open(concat_en, "w") as f:
        for p in en_clips:
            f.write(f"file '{p.resolve()}'\n")

    temp_en_v = scene_dir / "temp_en_cont_v.mp4"
    subprocess.run([
        ffmpeg_bin, '-y', '-f', 'concat', '-safe', '0', '-i', str(concat_en),
        '-c:v', 'copy', '-loglevel', 'error', str(temp_en_v)
    ], check=True)

    master_en_audio = scene_dir / f"{out_en_name}_audio.mp3"
    tension_en_wav = f"/tmp/tension_{scene_dir.name}_en.wav"
    sound_studio._build_psychological_tension_bed(tension_en_wav, duration_sec=en_total_sec + 5)

    subprocess.run([
        ffmpeg_bin, '-y',
        '-i', str(en_raw_audio),
        '-stream_loop', '-1', '-i', tension_en_wav,
        '-filter_complex',
        '[0:a]acompressor=threshold=-16dB:ratio=2.8:attack=5:release=60,loudnorm=I=-16:TP=-1.5:LRA=9[v];'
        f'[1:a]volume=0.07,afade=t=out:st={en_total_sec-3:.1f}:d=2.0[bg];'
        '[v][bg]amix=inputs=2:duration=first:dropout_transition=2[out]',
        '-map', '[out]',
        '-ar', '44100', '-ac', '2', '-c:a', 'libmp3lame', '-b:a', '192k',
        '-loglevel', 'error', str(master_en_audio)
    ], check=True)

    final_en = scene_dir / f"{out_en_name}.mp4"
    subprocess.run([
        ffmpeg_bin, '-y',
        '-i', str(temp_en_v),
        '-i', str(master_en_audio),
        '-map', '0:v:0', '-map', '1:a:0',
        '-c:v', 'libx264', '-crf', '22', '-preset', 'fast', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '160k',
        '-t', f"{en_total_sec:.2f}",
        '-loglevel', 'error', str(final_en)
    ], check=True)
    print(f"  ✓ English Final: {final_en.name} ({final_en.stat().st_size / (1024*1024):.2f} MB)")

    # Cleanup
    for p in ar_clips + en_clips:
        p.unlink(missing_ok=True)
    temp_ar_v.unlink(missing_ok=True)
    temp_en_v.unlink(missing_ok=True)
    concat_ar.unlink(missing_ok=True)
    concat_en.unlink(missing_ok=True)

# 1. ASSEMBLE SCENE 01
sc01_dir = Path("/home/user/production_vault/video_02_cosmic_signal/scene_01")
assemble_continuous_scene(
    scene_dir=sc01_dir,
    shot_count=6,
    ar_total_sec=66.0,
    en_total_sec=59.8,
    ar_raw_audio=sc01_dir / "scene_01_audio_ar.mp3",
    en_raw_audio=sc01_dir / "scene_01_audio_en.mp3",
    out_ar_name="scene_01_complete_cinematic_ar",
    out_en_name="scene_01_complete_cinematic_en"
)

# 2. ASSEMBLE SCENE 02
sc02_dir = Path("/home/user/production_vault/video_02_cosmic_signal/scene_02")
assemble_continuous_scene(
    scene_dir=sc02_dir,
    shot_count=6,
    ar_total_sec=75.5,
    en_total_sec=63.8,
    ar_raw_audio=sc02_dir / "scene_02_audio_ar.mp3",
    en_raw_audio=sc02_dir / "scene_02_audio_en.mp3",
    out_ar_name="scene_02_complete_cinematic_ar",
    out_en_name="scene_02_complete_cinematic_en"
)
