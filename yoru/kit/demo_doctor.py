# 新形式(アニメ医師)の動作確認: python3 demo_doctor.py で work/demo_doc.mp4 ができる
import sys, json, math, wave, struct
sys.path.insert(0,'.')
import numpy as np, cairo
import yoru
from base import text, PINK, WHITE, GRAY, prog, ease_out
# 合成音声(話している区間だけ音)
sr=24000; dur=7.0; t=np.arange(int(sr*dur))/sr
sig=np.zeros_like(t)
lines=[(0.3,2.2),(2.6,4.6),(5.0,6.4)]
for a,b in lines:
    m=(t>=a)&(t<b); sig[m]=np.sin(2*np.pi*180*t[m])*(0.5+0.5*np.abs(np.sin(2*np.pi*4*t[m])))
w=wave.open('work/demo_voice.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((sig*20000).astype(np.int16).tobytes()); w.close()
tm={"total":dur,"lines":[{"start":a,"end":b,"sub":s} for (a,b),s in zip(lines,["40〜70歳の男性で\n悩む人は何%？","軽いものも入れると52%","なんと2人に1人"])]}
json.dump(tm,open('work/demo_timing.json','w'),ensure_ascii=False)
def draw(ctx,t,b):
    text(ctx,"40〜70歳の男性",540,230,84,WHITE); text(ctx,"悩む人は何%？",540,350,96,PINK)
    k=ease_out(prog(t,b.S(1),b.S(1)+1.0))
    cx,cy,r=540,720,210
    ctx.set_line_width(56); ctx.set_source_rgb(0.2,0.2,0.22); ctx.new_path(); ctx.arc(cx,cy,r,0,2*math.pi); ctx.stroke()
    if k>0:
        ctx.set_source_rgb(*PINK); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.new_path(); ctx.arc(cx,cy,r,-math.pi/2,-math.pi/2+2*math.pi*0.52*k); ctx.stroke()
    text(ctx,f"{round(52*k)}%",cx,cy+50,150,WHITE)
    text(ctx,"出典: Feldman et al. 1994 J Urol",1040,1000,30,GRAY,align="right")
scene=dict(layout="doctor",variant="A",draw=draw)
b=yoru.Beat(tm); b.expr=["troubled","surprised","serious"]
from lipsync import envelope
b.env=envelope('work/demo_voice.wav',30)
for tt in (1.0,3.5,5.5): yoru.frame(scene,tt,b).write_to_png(f"work/demo_{tt}.png")
yoru.render(scene,b,'work/demo_doc.mp4')
