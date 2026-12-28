"""Assemble the 9:16 master. Example:
python export.py Movie.avi Mix.wav challenge Trailer.mp4
Pass 258 as the optional final parameter to make an early 10.75 second proof.
"""
from pathlib import Path
import subprocess as sp
import tempfile,sys,json
here=Path(__file__).resolve().parent
video=Path(sys.argv[1]).absolute()
music=Path(sys.argv[2]).absolute()
format_id=sys.argv[3]
output=Path(sys.argv[4]).absolute()
frames=int(sys.argv[5]) if len(sys.argv)>5 else 1032
def check(path):
    data=json.loads(sp.check_output(["ffprobe","-v","error","-select_streams","v","-count_packets","-show_entries","stream=width,height,r_frame_rate,nb_read_packets","-of","json",str(path)]))
    stream=data["streams"][0]
    assert (stream["width"],stream["height"])==(1080,1920),stream
    assert stream["r_frame_rate"]=="24/1",stream
    return int(stream["nb_read_packets"])
assert check(video)>=frames
duration=frames/24
fade=.357 if frames<1032 else .269
tag="До рассвета • С последнего автобуса" if format_id=="story" else "Что сделала «Астра 6.3» за 20 часов? • До рассвета"
with tempfile.TemporaryDirectory() as td:
    sp.run([sys.executable,str(here/"captions.py"),td],check=True)
    (Path(td)/"typefaces").symlink_to(here.parents[1]/"game/assets/ui")
    vf=("scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=accurate_rnd,format=yuv420p,"
        f"ass={format_id}.ass:fontsdir=typefaces,fade=t=out:st={duration-fade}:d={fade},setsar=1")
    sp.run(["ffmpeg","-v","error","-y","-threads","1","-filter_threads","1","-t",str(duration),"-i",str(video),
        "-i",str(music),"-map","0:v:0","-map","1:a:0","-map_metadata","-1","-t",str(duration),
        "-vf",vf,"-af",f"afade=t=out:st={duration-fade}:d={fade}","-c:v","libx264","-pix_fmt","yuv420p","-threads","2","-g","48",
        "-crf","17","-maxrate","11500k","-bufsize","17250k","-preset","fast","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
        "-c:a","aac","-b:a","192k","-ar","48000","-ac","2","-metadata","title="+tag,
        "-metadata","comment=Кадры из игры • Godot 4.7 / Blender • Декабрь 1998",
        "-movflags","+faststart",str(output)],check=True,cwd=td)
assert check(output)==frames
sp.run(["ffprobe","-v","error","-show_entries","format=duration,size:stream=codec_name,width,height,nb_frames,duration",str(output)],check=True)

