// 3D場面: 透ける体(心臓・血管・脳が光る) + 先生(候補A)。window.draw(状態) で1コマ描く
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const W = 1080, H = 1920, PINK = 0xff4f8c;
const load = async n => { let g; (await new GLTFLoader().loadAsync(`models/${n}.glb`)).scene.traverse(o => { if (o.isMesh) g = o.geometry; }); g.computeVertexNormals(); return g; };
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const rnd0 = (i, k) => { const x = Math.sin(i * 91.7 + k * 47.3) * 43758.5453; return x - Math.floor(x); };

window.init = async () => {
  const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  R.setSize(W, H); R.toneMapping = THREE.ACESFilmicToneMapping; document.body.appendChild(R.domElement);
  const env = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), .04).texture;

  // ---------- 体の場面 ----------
  const S = new THREE.Scene(); S.environment = env; S.environmentIntensity = .22;
  const cam = new THREE.PerspectiveCamera(30, W / H, .05, 50);
  const bgU = { tint: { value: new THREE.Color(0x10204a) } };
  const bg = new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: bgU,
    vertexShader: 'varying vec3 p; void main(){p=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'uniform vec3 tint; varying vec3 p; void main(){vec3 d=normalize(p); float g=exp(-pow(length(d-normalize(vec3(0.,.02,-1.)))*2.6,2.)); gl_FragColor=vec4(tint*(.06+.60*g),1.);}' }));
  S.add(bg);
  const key = new THREE.DirectionalLight(0xfff0e0, 2.4); key.position.set(1.6, 2.8, 2.2); S.add(key);
  const rimL = new THREE.DirectionalLight(0x4f8cff, 5); rimL.position.set(-2.4, 2, -1.8); S.add(rimL);
  const rimR = new THREE.DirectionalLight(PINK, 5); rimR.position.set(2.4, 1.6, -1.8); S.add(rimR);
  const man = new THREE.Group(); S.add(man);
  // 肌: xray=0 で普通の肌、1 で透ける(縁だけ光る)
  const skinU = { xray: { value: 0 }, glow: { value: new THREE.Color(0x5fa8ff) }, hot: { value: V(.03, 1.33, 0) } };
  const skin = new THREE.MeshPhysicalMaterial({ color: 0xd9a07c, roughness: .46, sheen: .3, clearcoat: .25, clearcoatRoughness: .45, transparent: true });
  skin.onBeforeCompile = s => {
    Object.assign(s.uniforms, skinU);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP0;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP0=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float xray; uniform vec3 glow; varying vec3 vP0;')
      .replace('#include <opaque_fragment>', `float fr=pow(1.-abs(dot(normalize(vViewPosition),normal)),1.7);
        float band=smoothstep(.55,.95,vP0.y); float k=xray;
        outgoingLight=mix(outgoingLight, outgoingLight*.30+glow*(fr*1.25+.03), k);
        float sh=smoothstep(.655,.665,vP0.y)*(1.-smoothstep(.985,.995,vP0.y))*(1.-step(.262,abs(vP0.x)));
        diffuseColor.a=mix(1., clamp(fr*.95+.13,0.,1.), k);
        outgoingLight=mix(outgoingLight, vec3(.012,.014,.03)+glow*fr*.5, sh); diffuseColor.a=mix(diffuseColor.a,.93,sh);
        #include <opaque_fragment>`);
  };
  const gMan = await load('man');
  const pre = new THREE.Mesh(gMan, new THREE.MeshBasicMaterial({ colorWrite: false, transparent: true })); pre.renderOrder = 4; man.add(pre);
  const body = new THREE.Mesh(gMan, skin); body.renderOrder = 5; man.add(body);
  // 臓器
  const org = new THREE.Group(); man.add(org);
  const heartM = new THREE.MeshStandardMaterial({ color: 0xd81a30, emissive: 0xff1020, emissiveIntensity: .8, roughness: .3 });
  const heart = new THREE.Mesh(await load('heart'), heartM); heart.position.set(.022, 1.325, .015); heart.scale.setScalar(1.12); org.add(heart);
  const brain = new THREE.Mesh(await load('brain'), new THREE.MeshStandardMaterial({ color: 0xffa0b8, emissive: 0xff5a90, emissiveIntensity: .15, roughness: .5 })); brain.position.set(0, 1.748, -.012); brain.scale.setScalar(.92); org.add(brain);
  // 髪(光る線)。s.hair={len:長さ0〜1, thin:薄くなる度合い0〜1, c:色}。頭頂と生え際から細く短くなる
  const NH = 1600, hairR = [], hp = new Float32Array(NH * 6), hc = new Float32Array(NH * 6);
  for (let i = 0, j = 0; i < NH; j++) {
    const u = rnd0(j, 7), w = rnd0(j, 9), th = Math.acos(1 - u * .95), ph = w * Math.PI * 2;       // 上半分の球面
    const n = V(Math.sin(th) * Math.cos(ph), Math.cos(th), Math.sin(th) * Math.sin(ph));
    if (n.z > .55 && n.y < .55) continue;                                                   // 顔の前は生やさない
    const p = V(n.x * .094, 1.70 + n.y * .117, .005 + n.z * .106);
    const crown = Math.max(0, n.y - .55) / .45, front = Math.max(0, n.z) * Math.max(0, n.y - .2);    // 頭頂・生え際ほど薄くなりやすい
    hairR.push({ p, n: V(n.x * .8, n.y + .35, n.z * .8 - .15).normalize(), L: .026 + .02 * rnd0(i, 11), s: Math.min(1, .25 + crown * .8 + front * .9) * (.6 + .4 * rnd0(i, 13)) }); i++;
  }
  const hg = new THREE.BufferGeometry(); hg.setAttribute('position', new THREE.BufferAttribute(hp, 3)); hg.setAttribute('color', new THREE.BufferAttribute(hc, 3));
  const hair = new THREE.LineSegments(hg, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); hair.renderOrder = 3; org.add(hair);
  const drawHair = h => {
    hair.visible = !!h; if (!h) return; const c = new THREE.Color(h.c ?? 0x7fd0ff);
    hairR.forEach((r, i) => { const k = clamp(1 - (h.thin ?? 0) * r.s * 1.35), L = r.L * (h.len ?? 1) * (.25 + .75 * k), b = k * (h.a ?? 1);
      hp.set([r.p.x, r.p.y, r.p.z, r.p.x + r.n.x * L, r.p.y + r.n.y * L, r.p.z + r.n.z * L], i * 6); hc.set([c.r * b * .5, c.g * b * .5, c.b * b * .5, c.r * b * 1.4, c.g * b * 1.4, c.b * b * 1.4], i * 6); });
    hg.attributes.position.needsUpdate = hg.attributes.color.needsUpdate = true;
  };
  // 血管(動脈=赤、静脈=青)。光の粒が流れる
  const vesselU = { t: { value: 0 }, amt: { value: 1 }, clog: { value: 0 } };
  const vm = (col, phase, fade = 0) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { ...vesselU, col: { value: new THREE.Color(col) }, ph: { value: phase }, fade: { value: fade } },
    vertexShader: 'varying vec2 u; varying vec3 n,v; void main(){u=uv; n=normalMatrix*normal; vec4 m=modelViewMatrix*vec4(position,1.); v=-m.xyz; gl_Position=projectionMatrix*m;}',
    fragmentShader: 'uniform float t,amt,ph,clog,fade; uniform vec3 col; varying vec2 u; varying vec3 n,v; void main(){float c=abs(dot(normalize(n),normalize(v))); float p=pow(.5+.5*sin(u.x*26.-t*9.*(1.-.75*clog)+ph),8.); gl_FragColor=vec4(col*(.42+1.5*p*(1.-.6*clog))*(.45+.55*c)*amt*mix(1.,1.-smoothstep(.55,1.,u.x),fade),1.);}' });
  const red = vm(0xff3038, 0), blue = vm(0x2f6bff, 2);
  const redF = vm(0xff3038, 0, 1), blueF = vm(0x2f6bff, 2, 1);
  const tube = (pts, r, m) => { if (r < .003) m = m === red ? redF : blueF; const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => V(...p))), 60, r, 8); const o = new THREE.Mesh(g, m); o.renderOrder = 2; org.add(o); };
  const hx = .012, hy = 1.37;
  for (const s of [-1, 1]) for (const [m, dx, k] of [[red, 0, 1], [blue, .012, .9]]) {
    const q = (x, y, z) => [s * (x + dx), y, z - dx * .6];
    tube([[hx, hy, 0], [s * .012, 1.47, -.005], q(.026, 1.56, .005), q(.030, 1.64, 0), q(.045, 1.72, .02)], .0042 * k, m);
    tube([[hx, hy + .05, 0], q(.06, 1.455, -.01), q(.15, 1.45, -.01), q(.225, 1.40, 0), q(.272, 1.27, .005), q(.313, 1.15, .005), q(.345, 1.04, .015), q(.372, .92, .045), q(.392, .83, .06)], .0044 * k, m);
    tube([q(.313, 1.15, .005), q(.318, 1.08, -.02), q(.350, .98, .01), q(.372, .90, .07)], .0026 * k, m);
    tube([[dx * .8, 1.02, -.02], q(.05, .95, -.01), q(.085, .86, .01), q(.108, .68, .012), q(.115, .5, -.01), q(.118, .3, -.01), q(.122, .08, .01)], .0055 * k, m);
    tube([q(.085, .86, .01), q(.14, .74, .03), q(.145, .6, .03), q(.125, .5, .03)], .0028 * k, m);
    tube([[hx, hy + .03, 0], q(.06, 1.42, .03), q(.11, 1.37, .05), q(.125, 1.29, .05), q(.11, 1.22, .05)], .0026 * k, m);
    tube([q(.11, 1.37, .05), q(.075, 1.33, .07), q(.06, 1.27, .075)], .0019 * k, m);
    tube([[dx * .5, 1.17, -.03], q(.045, 1.165, -.02), q(.075, 1.13, 0), q(.08, 1.08, .02)], .0028 * k, m);
    tube([[dx * .5, 1.11, -.03], q(.03, 1.09, .02), q(.045, 1.04, .05), q(.04, .99, .05)], .0022 * k, m);
  }
  tube([[hx, hy, 0], [.0, 1.44, -.01], [-.004, 1.42, -.04], [-.002, 1.3, -.05], [0, 1.15, -.035], [0, 1.02, -.02]], .0085, red);
  tube([[hx - .02, hy, 0], [-.02, 1.28, -.03], [-.016, 1.15, -.025], [.0, 1.02, -.02]], .0078, blue);
  // 並んだ人(人数・割合を見せる)。s.crowd=[{x,z,c,b,rot}]
  const crowd = [], cg = new THREE.Group(); S.add(cg);
  for (let i = 0; i < 10; i++) {
    const g = new THREE.Group(), u = { c: { value: new THREE.Color() }, b: { value: 1 } };
    const pm = new THREE.Mesh(gMan, new THREE.MeshBasicMaterial({ colorWrite: false, transparent: true })); pm.renderOrder = 10 + i * 2; g.add(pm);
    const m = new THREE.Mesh(gMan, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: u,
      vertexShader: 'varying vec3 n,v,q; void main(){q=position; n=normalMatrix*normal; vec4 m=modelViewMatrix*vec4(position,1.); v=-m.xyz; gl_Position=projectionMatrix*m;}',
      fragmentShader: 'uniform vec3 c; uniform float b; varying vec3 n,v,q; void main(){float d=abs(dot(normalize(n),normalize(v))); float f=pow(1.-d,1.6); float sh=smoothstep(.655,.665,q.y)*(1.-smoothstep(.985,.995,q.y))*(1.-step(.262,abs(q.x))); vec3 k=c*(.10+.22*d*d+f*1.15)*b; gl_FragColor=vec4(mix(k,c*f*.5*b+.008,sh*.8),.93);}' }));
    m.renderOrder = 11 + i * 2; g.add(m); cg.add(g); crowd.push({ g, u });
  }
  // 漂う粒
  const N = 240, pp = new Float32Array(N * 3), rnd = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
  for (let i = 0; i < N; i++) { pp[i * 3] = (rnd(i, 1) - .5) * 2.4; pp[i * 3 + 1] = rnd(i, 2) * 2.4; pp[i * 3 + 2] = (rnd(i, 3) - .7) * 2.4; }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pp, 3));
  const dot = document.createElement('canvas'); dot.width = dot.height = 32; { const c = dot.getContext('2d'), g = c.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, '#fff'); g.addColorStop(1, '#fff0'); c.fillStyle = g; c.fillRect(0, 0, 32, 32); }
  const dust = new THREE.Points(pg, new THREE.PointsMaterial({ size: .014, map: new THREE.CanvasTexture(dot), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: 0x88b4ff, opacity: .5 })); S.add(dust);
  const comp = new EffectComposer(R, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
  comp.addPass(new RenderPass(S, cam)); const bloom = new UnrealBloomPass(new THREE.Vector2(W / 4, H / 4), .5, .6, .55); comp.addPass(bloom); comp.addPass(new OutputPass());

  // ---------- 先生 ----------
  const D = new THREE.Scene(); D.environment = env; D.environmentIntensity = .38;
  const dl = new THREE.DirectionalLight(0xfff3e6, 1.7); dl.position.set(3, 4, 6); D.add(dl);
  const dr = new THREE.DirectionalLight(0x6fa0ff, 3.5); dr.position.set(-5, 3, -4); D.add(dr);
  const dr2 = new THREE.DirectionalLight(PINK, 3); dr2.position.set(5, 2, -4); D.add(dr2);
  const dc = new THREE.PerspectiveCamera(22, 1, .1, 100); dc.position.set(.8, -.7, 15.5); dc.lookAt(.1, -1.05, 0);
  const std = (c, r = .55, o = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: r, sheen: .25, ...o });
  const doc = new THREE.Group(); D.add(doc); const head = new THREE.Group(); doc.add(head); head.scale.setScalar(1.12);
  const add = (p, g, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); p.add(o); return o; };
  const mSkin = std(0xe9a27c, .55), mHair = std(0x1a1a26, .55), mInk = std(0x0d0d12, .3, { clearcoat: .6 });
  add(head, await load('doc_head'), mSkin); add(head, await load('doc_hair'), mHair);
  add(doc, await load('doc_shirt'), std(0x1b1b24, .7)); add(doc, await load('doc_coat'), std(0xf1f3fa, .65)); add(doc, await load('doc_lapel'), std(0xd5dcef, .65));
  const eyes = [], brows = [];
  const rr = (w, h, r) => { const s = new THREE.Shape(); s.moveTo(-w + r, -h); s.lineTo(w - r, -h); s.quadraticCurveTo(w, -h, w, -h + r); s.lineTo(w, h - r); s.quadraticCurveTo(w, h, w - r, h); s.lineTo(-w + r, h); s.quadraticCurveTo(-w, h, -w, h - r); s.lineTo(-w, -h + r); s.quadraticCurveTo(-w, -h, -w + r, -h); return s; };
  const tb = (pts, r, m, closed = false, p = head) => add(p, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, closed), 90, r, 10, closed), m);
  for (const s of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(s * .345, -.02, .70); e.rotation.y = s * .12; head.add(e);
    add(e, new THREE.SphereGeometry(.205, 40, 28), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .12, clearcoat: 1 })).scale.set(.92, 1.1, .62);
    const ir = new THREE.Group(); ir.position.set(-s * .02, -.005, .098); e.add(ir);
    add(ir, new THREE.SphereGeometry(.112, 32, 20), std(0x2f6fd0, .15, { clearcoat: 1 })).scale.z = .35;
    add(ir, new THREE.SphereGeometry(.064, 28, 18), new THREE.MeshBasicMaterial({ color: 0x05060a }), 0, 0, .025).scale.z = .35;
    add(ir, new THREE.SphereGeometry(.03, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffffff }), .04, .045, .045).scale.z = .4;
    const lid = add(e, new THREE.SphereGeometry(.222, 40, 24, 0, Math.PI * 2, 0, Math.PI / 2), mSkin); lid.scale.set(.93, 1.1, .66);
    eyes.push({ e, ir, lid });
    const br = new THREE.Group(); br.position.set(s * .36, .36, .80); br.rotation.y = s * .30; head.add(br);
    const bm = add(br, new THREE.CapsuleGeometry(.05, .30, 8, 16), mHair); bm.rotation.z = Math.PI / 2; bm.scale.z = .7; brows.push({ br, s });
    const pts = rr(.275, .225, .09).getPoints(14).slice(0, -1).map(p => V(s * .36 + p.x, -.03 + p.y, .955 - .10 * Math.abs(p.x + s * .36) - .02 * s * 0));
    tb(pts, .028, mInk, true); tb([V(s * .63, .05, .885), V(s * .84, .05, .55), V(s * .92, .03, .05)], .026, mInk);
  }
  tb([V(-.09, 0, .955), V(0, .035, .985), V(.09, 0, .955)], .026, mInk);
  // 口(形はキャンバスに描いて顔に沿わせる)
  const mc = document.createElement('canvas'); mc.width = 256; mc.height = 192; const mx = mc.getContext('2d'), mt = new THREE.CanvasTexture(mc); mt.colorSpace = THREE.SRGBColorSpace;
  const mg = new THREE.PlaneGeometry(.86, .645, 16, 12); { const a = mg.attributes.position; for (let i = 0; i < a.count; i++) { const x = a.getX(i), y = a.getY(i); a.setZ(i, -.42 * x * x - .22 * y * y); } }
  const mouthP = add(head, mg, new THREE.MeshBasicMaterial({ map: mt, transparent: true, toneMapped: false, depthTest: false }), 0, -.55, .82); mouthP.rotation.x = .10;
  const drawMouth = (m, ex) => {
    const c = mx; c.clearRect(0, 0, 256, 192); c.lineCap = c.lineJoin = 'round'; c.strokeStyle = '#3a1518'; c.lineWidth = 9; c.translate(128, 84);
    const sm = ex === 'smile' ? 1 : ex === 'troubled' ? -.7 : ex === 'normal' ? .5 : 0, w = ex === 'surprised' ? 30 : 46 - 6 * m, o = 8 + 52 * m;
    c.beginPath();
    if (m < .08) { c.moveTo(-w, -6 * sm); c.quadraticCurveTo(0, 22 * sm, w, -6 * sm); c.stroke(); }
    else { const q = new Path2D(); q.moveTo(-w, -6 * sm); q.quadraticCurveTo(0, -12 + 8 * sm, w, -6 * sm); q.bezierCurveTo(w * .9, o * 1.15, -w * .9, o * 1.15, -w, -6 * sm); q.closePath(); c.fillStyle = '#5a1420'; c.fill(q); c.save(); c.clip(q); c.fillStyle = '#fff'; c.fillRect(-60, -24, 120, 24 + 5 * sm + 4); c.fillStyle = '#ee6a78'; c.beginPath(); c.ellipse(0, o * 1.0, w * .7, o * .45, 0, 0, 7); c.fill(); c.restore(); c.stroke(q); }
    c.setTransform(1, 0, 0, 1, 0, 0); mt.needsUpdate = true;
  };
  // 聴診器・名札
  const mPink = std(PINK, .35, { clearcoat: .6 });
  tb([V(-.50, -1.62, -.15), V(-.54, -1.95, .48), V(-.44, -2.45, .84), V(-.18, -2.95, .92), V(0, -3.10, .90), V(.18, -2.95, .92), V(.44, -2.45, .84), V(.54, -1.95, .48), V(.50, -1.62, -.15)], .058, mPink, false, doc);
  tb([V(0, -3.10, .90), V(.02, -3.3, .86), V(0, -3.45, .84)], .058, mPink, false, doc);
  const disc = add(doc, new THREE.CylinderGeometry(.19, .19, .1, 40), std(0xd7dbe6, .2, { metalness: .9 }), 0, -3.6, .86); disc.rotation.x = Math.PI / 2;
  const tag = add(doc, new THREE.BoxGeometry(.46, .26, .04), std(0xffffff, .4), .93, -2.95, .66); tag.rotation.set(-.15, .45, 0);
  add(tag, new THREE.BoxGeometry(.13, .04, .02), mPink, -.12, 0, .025); add(tag, new THREE.BoxGeometry(.04, .13, .02), mPink, -.12, 0, .025);
  const arms = [];
  const mCoat = std(0xf1f3fa, .65);
  for (const s of [-1, 1]) {
    const a = new THREE.Group(); a.position.set(s * 1.38, -2.25, -.12); doc.add(a);
    const u = add(a, new THREE.CapsuleGeometry(.40, 1.0, 12, 24), mCoat, 0, -.55, 0);
    const el = new THREE.Group(); el.position.set(0, -1.2, 0); a.add(el);
    add(el, new THREE.CapsuleGeometry(.33, .8, 12, 24), mCoat, 0, -.45, 0); add(el, new THREE.CylinderGeometry(.35, .35, .16, 28), std(0xd5dcef, .65), 0, -.98, 0);
    const hd = new THREE.Group(); hd.position.set(0, -1.22, 0); el.add(hd);
    add(hd, new THREE.SphereGeometry(.25, 24, 18), mSkin).scale.set(1, 1.05, .7);
    const fing = []; for (let i = 0; i < 4; i++) { const f = add(hd, new THREE.CapsuleGeometry(.068, .24, 8, 12), mSkin, (i - 1.5) * .125, -.32, 0); fing.push(f); }
    const th = add(hd, new THREE.CapsuleGeometry(.07, .18, 8, 12), mSkin, -s * .26, -.06, .06); th.rotation.z = -s * .7;
    arms.push({ a, el, hd, fing, s });
  }
  // ---------- 合成 ----------
  const out = document.createElement('canvas'); out.width = W; out.height = H; const o = out.getContext('2d'); window.out = out;
  const F = (px, w = 900) => `${w} ${px}px "Noto Sans CJK JP"`, pk = '#ff4f8c';
  // 1行の文字。{ } で囲んだ部分はピンク
  const line = (str, x, y, px, al = 1, k = 1, max = 980) => {
    o.save(); o.globalAlpha = al; o.font = F(px); const plain = str.replace(/[{}]/g, ''); let w = o.measureText(plain).width; if (w > max) { px *= max / w; o.font = F(px); w = o.measureText(plain).width; }
    o.translate(x, y); o.scale(k, k); let cx = -w / 2, hot = false; o.lineJoin = 'round'; o.textBaseline = 'middle';
    for (const pass of [0, 1]) { cx = -w / 2; hot = false; for (const seg of str.split(/([{}])/)) { if (seg === '{') { hot = true; continue; } if (seg === '}') { hot = false; continue; } if (!seg) continue;
      if (pass) { o.fillStyle = hot ? pk : '#fff'; o.fillText(seg, cx, 0); } else { o.strokeStyle = 'rgba(4,6,20,.92)'; o.lineWidth = px * .26; o.strokeText(seg, cx, 0); } cx += o.measureText(seg).width; } }
    o.restore(); };
  const overlay = s => {
    for (const l of s.text ?? []) line(l.s, l.x ?? 540, l.y, l.px, l.a ?? 1, l.k ?? 1, l.max);
    if (s.ring && s.ring.a > 0) { const { x, y, r, v, label, a, num } = s.ring; o.save(); o.globalAlpha = a; o.fillStyle = 'rgba(4,6,20,.72)'; o.beginPath(); o.arc(x, y, r * 1.2, 0, 7); o.fill(); o.lineWidth = r * .2; o.strokeStyle = 'rgba(255,255,255,.16)'; o.beginPath(); o.arc(x, y, r, 0, 7); o.stroke(); o.strokeStyle = pk; o.lineCap = 'round'; if (v > .004) { o.beginPath(); o.arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * v); o.stroke(); } o.restore(); line(num, x, y + 4, r * .62, a); if (label) line(label, x, y + r * 1.48, 40, a); }
    for (const b of s.bars ?? []) { const { x, y, w, h, v, num, label, a, hot } = b; o.save(); o.globalAlpha = a; const bar = (hh, st) => { o.fillStyle = st; o.beginPath(); o.roundRect(x - w / 2, y - hh, w, hh, Math.min(18, hh / 2)); o.fill(); };
      bar(h, 'rgba(4,6,20,.72)'); bar(h, 'rgba(255,255,255,.12)'); if (v > .004) bar(h * v, hot ? pk : '#7fb4ff'); o.restore(); line(num, x, y - h * v - 58, b.px ?? 84, a); line(label, x, y + 46, 46, a, 1, b.lw ?? 460); }
    for (const c of s.tags ?? []) { o.save(); o.globalAlpha = c.a; o.translate(c.x, c.y); o.scale(c.k, c.k); o.font = F(54); const w = o.measureText(c.s).width + 70; o.fillStyle = 'rgba(6,8,24,.86)'; o.strokeStyle = pk; o.lineWidth = 5; o.beginPath(); o.roundRect(-w / 2, -48, w, 96, 26); o.fill(); o.stroke(); o.fillStyle = '#fff'; o.textAlign = 'center'; o.textBaseline = 'middle'; o.fillText(c.s, 0, 3); o.restore(); }
    if (s.src) { o.font = F(26, 500); o.fillStyle = 'rgba(255,255,255,.62)'; o.textAlign = 'right'; o.textBaseline = 'alphabetic'; o.fillText(s.src, 1050, 1890); o.textAlign = 'left'; }
    if (s.fade) { o.fillStyle = `rgba(0,0,0,${s.fade})`; o.fillRect(0, 0, W, H); }
  };
  window.draw = s => {
    const t = s.t;
    skinU.xray.value = s.xray; skin.depthWrite = false;
    org.visible = s.xray > .02;
    bgU.tint.value.setHex(s.bg ?? 0x1a2f6a); skinU.glow.value.setHex(s.glow ?? 0x5fa8ff);
    const beat = Math.pow(Math.max(0, Math.sin(t * Math.PI * 2 * 1.15)), 6) + .5 * Math.pow(Math.max(0, Math.sin(t * Math.PI * 2 * 1.15 - 1.1)), 8);
    heart.scale.setScalar(.86 * (1 + .13 * beat) * (s.heartK ?? 1)); heartM.emissiveIntensity = (.06 + .55 * beat) * (s.heart ?? 1);
    drawHair(s.hair); brain.visible = (s.brain ?? 1) > .01; vesselU.t.value = t; vesselU.amt.value = s.xray * (s.vessel ?? 1); vesselU.clog.value = s.clog ?? 0;
    const cr = s.crowd ?? []; man.visible = !cr.length;
    crowd.forEach(({ g, u }, i) => { const c = cr[i]; g.visible = !!c; if (c) { g.position.set(c.x, c.y ?? 0, c.z ?? 0); g.rotation.y = c.rot ?? 0; u.c.value.setHex(c.c); u.b.value = c.b ?? 1; } });
    body.visible = pre.visible = s.body !== 0;
    man.rotation.y = s.rot ?? 0; const br = Math.sin(t * 1.7); man.scale.set(1 + .004 * br, 1, 1 + .010 * br);
    cam.position.set(...s.cam); cam.lookAt(...s.look); cam.setViewOffset(W, H, 0, s.shift ?? 0, W, H);
    dust.position.y = (t * .03) % .4; dust.rotation.y = t * .03; bloom.strength = s.bloom ?? .45;
    R.setScissorTest(false); R.setViewport(0, 0, W, H); R.autoClear = true; comp.render();
    if (s.doc) {
      const d = s.doc; drawMouth(d.mouth, d.expr); const ex = d.expr;
      const open = (ex === 'surprised' ? 1.35 : ex === 'serious' ? .86 : ex === 'troubled' ? .95 : ex === 'smile' ? .92 : 1) * (1 - d.blink);
      for (const { ir, lid, e } of eyes) { lid.rotation.x = THREE.MathUtils.lerp(1.25, -.95, clamp(open / 1.2)); ir.scale.setScalar(ex === 'surprised' ? .86 : 1.06); ir.position.x = (d.lookX ?? 0) * .05; e.scale.y = ex === 'surprised' ? 1.08 : 1; }
      const B = { normal: [0, -.02], surprised: [.07, .10], serious: [-.10, -.30], smile: [.05, .08], troubled: [.05, .32] }[ex];
      for (const { br, s: q } of brows) { br.position.y = .36 + B[0]; br.rotation.z = -q * B[1]; }
      head.rotation.set(d.hx ?? 0, d.hy ?? 0, d.hz ?? 0); head.position.y = -.18 + .02 * Math.sin(t * 2.2) + .05 * d.mouth; doc.rotation.y = .10 + (d.by ?? 0); doc.scale.y = 1 + .004 * Math.sin(t * 1.9);
      for (const { a, el, hd, fing, s: q } of arms) {
        const up = q < 0 ? 0 : (d.point ?? 0);          // 画面右の手で指す
        a.rotation.set(-.25 - .35 * up, 0, q * (.16 + .30 * up)); el.rotation.set(-.55 - 1.55 * up + .04 * Math.sin(t * 2.6), 0, -q * (.22 - .1 * up)); hd.rotation.y = 0;
        fing.forEach((f, i) => { const curl = up > .5 && i !== (q > 0 ? 0 : 3); f.scale.y = curl ? .45 : 1; f.position.y = curl ? -.22 : -.32; f.position.z = curl ? .1 : 0; });
      }
      const [x, y, w, h] = d.box; R.autoClear = false; R.clearDepth(); R.setRenderTarget(null); R.setViewport(x, H - y - h, w, h); dc.aspect = w / h; dc.updateProjectionMatrix(); R.render(D, dc); R.autoClear = true;
    }
    o.drawImage(R.domElement, 0, 0); overlay(s);
  };
  window.ready = true;
};
window.init().catch(e => { window.err = e.stack; });
