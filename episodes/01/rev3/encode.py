"""Full resolution RGB to BT.709 H.264 using PyAV. Attach the completed audio only once."""
from pathlib import Path
import subprocess,time,os
import av
from pen import B,FPS

def write(name,frames,draw,v=False,sound=True):
    start=time.perf_counter()
    tmp=B/(name+'.raw.mp4');output=B/(name+'.mp4')
    w,h=(1080,1920) if v else (1920,1080)
    with av.open(str(tmp),'w') as out:
        stream=out.add_stream('libx264',rate=FPS)
        stream.width=w;stream.height=h;stream.pix_fmt='yuv420p'
        stream.options={'preset':'veryfast','crf':'17','threads':'3'}
        stream.codec_context.colorspace=1
        stream.codec_context.color_trc=1
        stream.codec_context.color_primaries=1
        for i in range(frames):
            a=draw(i)
            frame=av.VideoFrame.from_numpy_buffer(a.buf,'rgba').reformat(format='yuv420p',dst_colorspace=1)
            frame.pts=i
            for packet in stream.encode(frame):out.mux(packet)
        for packet in stream.encode():out.mux(packet)
    cmd=['ffmpeg','-nostdin','-v','error','-y','-i',str(tmp)]
    if sound:cmd+=['-i',str(B/(name+'.wav')),'-c:a','aac','-ar','48000','-b:a','160k']
    target=B/(name+'.tmp.mp4')
    subprocess.run(cmd+['-c:v','copy','-movflags','faststart',str(target)],check=True)
    target.replace(output)
    print(name,frames,'frames',round(time.perf_counter()-start,2),'seconds elapsed',flush=True)
