#!/usr/bin/env python3
"""Lossless Godot Movie Maker frame sequence to a full continuous gameplay film.
Keep a validated H.264 segment before releasing any corresponding scratch frames.
Run with a dedicated new directory, of which this process owns the scratch files.
"""
import argparse,json,os,re,subprocess as sp,sys,shutil,time,tempfile,math
from pathlib import Path
from statistics import median

def run(*a,stdout=None,**kw):
    return sp.run([str(x) for x in a],check=True,stdout=stdout,**kw)

def check_movie(f,stream="v:0",count=True):
    o=run('ffprobe','-v','error','-select_streams',stream,'-show_entries','stream=nb_read_frames,codec_name,duration,width,height,sample_rate,channels,nb_frames',*(['-count_frames'] if count else []),'-of','json',f,stdout=sp.PIPE)
    return json.loads(o.stdout)['streams'][0]

def trange(f):
    m=re.search(r'(\d+)$',f.stem)
    return int(m[1])

def complete(f):
    # PNG files are born before the last scanline is written.
    if f.stat().st_size<128:return False
    with f.open('rb') as r:
        r.seek(-12,os.SEEK_END)
        return r.read()==b'\x00\x00\x00\x00IEND\xaeB\x60\x82'

def movietake(dest,fps,batch,crf,quality,cmd,attach=False):
    scratch=dest.parent/('frames-'+dest.stem)
    scratch.mkdir(parents=True,exist_ok=attach)
    log=scratch/'capture.log'
    if not attach:
        with log.open('wb') as l:
            task=sp.Popen([*cmd[:1],"--fixed-fps",str(fps),"--write-movie",str(scratch/"f.png"),*cmd[1:]],stdout=l,stderr=sp.STDOUT)
    else:
        task=None
    def running():
        return task is not None and task.poll() is None
    clock=time.monotonic()
    fragments=sorted(scratch.glob('part-[0-9][0-9][0-9][0-9][0-9].mp4'))
    done=sum(int(check_movie(f)['nb_read_frames']) for f in fragments)
    try:
        while True:
            live=running()
            ff=sorted(scratch.glob('f*.png'),key=trange)
            if not ff and not live: break
            if (live and len(ff)<batch) or (ff and not complete(ff[min(len(ff),batch)-1])):
                if not live:raise RuntimeError('Open PNG after engine exit')
                time.sleep(.53)
                continue
            frames=ff[:batch]
            number=trange(frames[0])
            assert number==done and all(trange(x)==done+i for i,x in enumerate(frames)),(ff[0],done)
            pattern=frames[0].name[:len(frames[0].name)-len(str(number))-4].rstrip("0")
            digits=len(frames[0].stem)-len(pattern)
            part=scratch/("part-%05d.mp4"%len(fragments))
            pending=part.with_name(part.stem+"-pending.mp4")
            run("ffmpeg","-v","error","-nostdin","-y","-threads","1","-framerate",fps,"-start_number",number,"-i",scratch/(pattern+f"%0{digits}d.png"),"-an","-frames:v",len(frames),"-vf","scale=out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-crf",crf,"-preset",quality,"-g",fps*3,"-threads","1","-video_track_timescale",fps*1000,"-movflags","+faststart",pending)
            tmp=check_movie(pending)
            assert tmp["codec_name"]=="h264" and int(tmp["nb_read_frames"])==len(frames)
            pending.rename(part)
            # Only data created by this invocation, in this fresh dedicated scratch dir.
            for path in frames:path.unlink()
            fragments.append(part)
            done+=len(frames)
            now=time.monotonic()
            free=shutil.disk_usage(scratch).free//2**20
            print(f"{done} frames ({done/fps:.1f} s) | fragments {sum(x.stat().st_size for x in fragments)/2**20:.2f} MiB | {free} MiB free | elapsed {now-clock:.2f} s",flush=True)
            if free<256:raise RuntimeError("Insufficient space for scratch movie")
        if task is not None and task.wait():raise RuntimeError("Engine failed. See "+str(log))
        sound=next(scratch.glob('*.wav'))
        meta=check_movie(sound,'a:0',False)
        duration=done/fps
        if abs(float(meta['duration'])-duration)>.17:raise RuntimeError((meta,duration))
        join=scratch/"list.txt"
        join.write_text("".join(f"file '{x.name}'\n" for x in fragments))
        run("ffmpeg","-v","error","-nostdin","-n","-f","concat","-safe","1","-i",join,"-i",sound,"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","176k","-movflags","+faststart",dest)
        result=check_movie(dest)
        assert int(result['nb_read_frames'])==done and abs(float(result['duration'])-duration)<.18
        af=check_movie(dest,'a:0',False)
        assert abs(float(af['duration'])-duration)<.18
        print(result,af)
    finally:
        if running():
            task.terminate()
            task.wait(timeout=12)
if __name__=="__main__":
    pa=argparse.ArgumentParser()
    pa.add_argument("--fps",default=24,type=int)
    pa.add_argument("--batch",default=120,type=int)
    pa.add_argument("--crf",default=18,type=int)
    pa.add_argument("--quality",default="veryfast")
    pa.add_argument("--attach",action="store_true")
    pa.add_argument("dest",type=Path)
    pa.add_argument("engine",nargs=argparse.REMAINDER)
    opt=pa.parse_args()
    movietake(opt.dest.resolve(),opt.fps,opt.batch,opt.crf,opt.quality,opt.engine,opt.attach)
