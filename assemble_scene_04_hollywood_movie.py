import subprocess
from pathlib import Path
import sys
sys.path.insert(0, '/home/user/media-empire-autopilot')
import sound_studio

ffmpeg_bin = '/usr/local/bin/ffmpeg'
sc04 = Path('/home/user/production_vault/video_02_cosmic_signal/scene_04')
shot_count = 10

# Audio durations
ar_sec = 73.07
en_sec = 69.57

ar_shot_dur = ar_sec / shot_count   # ~7.30s
en_shot_dur = en_sec / shot_count   # ~6.95s

# 1. ARABIC ASSEMBLY (10 unique forward cuts)
print(f"Building Arabic Scene 04: 10 unique non-repeating movie cuts ({ar_shot_dur:.2f}s each)...")
ar_clips = []
for i in range(1, shot_count + 1):
    in_mp4 = sc04 / f"shot_{i:02d}_animated.mp4"
    out_clip = f"/tmp/sc04_ar_shot_{i:02d}.mp4"
    # Pure linear forward play with no repetition
    pts_factor = ar_shot_dur / 5.37
    filter_str = f"[0:v]setpts={pts_factor:.3f}*PTS,scale=1280:720,fps=30[out]"
    subprocess.run([
        ffmpeg_bin, '-y', '-i', str(in_mp4),
        '-filter_complex', filter_str,
        '-map', '[out]',
        '-c:v', 'libx264', '-crf', '26', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30',
        '-loglevel', 'error', out_clip
    ], check=True)
    ar_clips.append(out_clip)

concat_ar_txt = "/tmp/sc04_ar_concat.txt"
with open(concat_ar_txt, "w") as f:
    for p in ar_clips:
        f.write(f"file '{p}'\n")

temp_ar_v = "/tmp/sc04_ar_v.mp4"
subprocess.run([
    ffmpeg_bin, '-y', '-f', 'concat', '-safe', '0', '-i', concat_ar_txt,
    '-c', 'copy', '-loglevel', 'error', temp_ar_v
], check=True)

# Master audio with psychological tension bed
raw_ar_audio = sc04 / "scene_04_audio_ar.mp3"
master_ar_audio = "/tmp/sc04_ar_master.mp3"
tension_ar = "/tmp/tension_sc04_ar.wav"
sound_studio._build_psychological_tension_bed(tension_ar, duration_sec=ar_sec + 5)

subprocess.run([
    ffmpeg_bin, '-y',
    '-i', str(raw_ar_audio),
    '-stream_loop', '-1', '-i', tension_ar,
    '-filter_complex',
    '[0:a]acompressor=threshold=-16dB:ratio=2.8:attack=5:release=60,loudnorm=I=-16:TP=-1.5:LRA=9[v];'
    f'[1:a]volume=0.07,afade=t=out:st={ar_sec-3:.1f}:d=2.0[bg];'
    '[v][bg]amix=inputs=2:duration=first:dropout_transition=2[out]',
    '-map', '[out]',
    '-ar', '44100', '-ac', '2', '-c:a', 'libmp3lame', '-b:a', '128k',
    '-loglevel', 'error', master_ar_audio
], check=True)

final_ar = sc04 / "scene_04_complete_cinematic_ar.mp4"
subprocess.run([
    ffmpeg_bin, '-y',
    '-i', temp_ar_v,
    '-i', master_ar_audio,
    '-map', '0:v:0', '-map', '1:a:0',
    '-c:v', 'libx264', '-crf', '26', '-b:v', '650k', '-maxrate', '850k', '-bufsize', '1200k',
    '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '128k',
    '-t', f"{ar_sec:.2f}",
    '-loglevel', 'error', str(final_ar)
], check=True)
print(f"  ✓ AR Final: {final_ar.name} ({final_ar.stat().st_size / (1024*1024):.2f} MB)")

# 2. ENGLISH ASSEMBLY (10 unique forward cuts)
print(f"Building English Scene 04: 10 unique non-repeating movie cuts ({en_shot_dur:.2f}s each)...")
en_clips = []
for i in range(1, shot_count + 1):
    in_mp4 = sc04 / f"shot_{i:02d}_animated.mp4"
    out_clip = f"/tmp/sc04_en_shot_{i:02d}.mp4"
    pts_factor = en_shot_dur / 5.37
    filter_str = f"[0:v]setpts={pts_factor:.3f}*PTS,scale=1280:720,fps=30[out]"
    subprocess.run([
        ffmpeg_bin, '-y', '-i', str(in_mp4),
        '-filter_complex', filter_str,
        '-map', '[out]',
        '-c:v', 'libx264', '-crf', '26', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30',
        '-loglevel', 'error', out_clip
    ], check=True)
    en_clips.append(out_clip)

concat_en_txt = "/tmp/sc04_en_concat.txt"
with open(concat_en_txt, "w") as f:
    for p in en_clips:
        f.write(f"file '{p}'\n")

temp_en_v = "/tmp/sc04_en_v.mp4"
subprocess.run([
    ffmpeg_bin, '-y', '-f', 'concat', '-safe', '0', '-i', concat_en_txt,
    '-c', 'copy', '-loglevel', 'error', temp_en_v
], check=True)

raw_en_audio = sc04 / "scene_04_audio_en.mp3"
master_en_audio = "/tmp/sc04_en_master.mp3"
tension_en = "/tmp/tension_sc04_en.wav"
sound_studio._build_psychological_tension_bed(tension_en, duration_sec=en_sec + 5)

subprocess.run([
    ffmpeg_bin, '-y',
    '-i', str(raw_en_audio),
    '-stream_loop', '-1', '-i', tension_en,
    '-filter_complex',
    '[0:a]acompressor=threshold=-16dB:ratio=2.8:attack=5:release=60,loudnorm=I=-16:TP=-1.5:LRA=9[v];'
    f'[1:a]volume=0.07,afade=t=out:st={en_sec-3:.1f}:d=2.0[bg];'
    '[v][bg]amix=inputs=2:duration=first:dropout_transition=2[out]',
    '-map', '[out]',
    '-ar', '44100', '-ac', '2', '-c:a', 'libmp3lame', '-b:a', '128k',
    '-loglevel', 'error', master_en_audio
], check=True)

final_en = sc04 / "scene_04_complete_cinematic_en.mp4"
subprocess.run([
    ffmpeg_bin, '-y',
    '-i', temp_en_v,
    '-i', master_en_audio,
    '-map', '0:v:0', '-map', '1:a:0',
    '-c:v', 'libx264', '-crf', '26', '-b:v', '650k', '-maxrate', '850k', '-bufsize', '1200k',
    '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '128k',
    '-t', f"{en_sec:.2f}",
    '-loglevel', 'error', str(final_en)
], check=True)
print(f"  ✓ EN Final: {final_en.name} ({final_en.stat().st_size / (1024*1024):.2f} MB)")

# Clean /tmp files
for p in ar_clips + en_clips:
    Path(p).unlink(missing_ok=True)
Path(temp_ar_v).unlink(missing_ok=True)
Path(temp_en_v).unlink(missing_ok=True)
Path(concat_ar_txt).unlink(missing_ok=True)
Path(concat_en_txt).unlink(missing_ok=True)
Path(master_ar_audio).unlink(missing_ok=True)
Path(master_en_audio).unlink(missing_ok=True)
Path(tension_ar).unlink(missing_ok=True)
Path(tension_en).unlink(missing_ok=True)
print("Finished rendering Scene 04 as a true Hollywood movie!")
