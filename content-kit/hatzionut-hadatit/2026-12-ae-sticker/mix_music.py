"""Add Splice music bed (MNT_RDS_80_synth_pulse_deckard_full_Cm.wav, looped with crossfade) under voice + sfx.
Bed ~20 dB under the voice, ducked further while he speaks (sidechain), fade in/out. Output out/finance-reply-fx-music.mp4"""
import os, subprocess
H = os.path.dirname(os.path.abspath(__file__)); W = H + '/work'; D = 64.77
fc = ('[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asplit[v][vk];'
      '[3:a]aformat=sample_fmts=fltp:channel_layouts=stereo,asplit[m1][m2];[m1][m2]acrossfade=d=2:c1=tri:c2=tri,'
      f'atrim=0:{D},loudnorm=I=-14:TP=-2,aresample=48000,volume=-20dB,afade=t=in:d=0.6,afade=t=out:st={D-2.8}:d=2.8[mb];'
      '[mb][vk]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=450:makeup=1[md];'
      f'[2:a]aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:{D}[s];'
      f'[v][s][md]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.89,atrim=0:{D}[a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', W + '/video.mp4', '-i', H + '/src/v.mp4', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', W + '/sfx.f32',
    '-i', W + '/music.wav', '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
    '-c:v', 'libx264', '-crf', '23', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
    '-movflags', '+faststart', H + '/out/finance-reply-fx-music.mp4'], check=True)
print('ok')
