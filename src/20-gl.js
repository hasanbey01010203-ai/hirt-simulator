// ---------- Çizim: gökyüzü, ışık, son işlem ----------
const KAL = [ // kalite basamakları
  { ad: 'Düşük', dpr: 1, golge: 1024, golgeUz: 34, ao: 0, bloom: 0, msaa: 0, isin: 0, uzak: 170, npc: 14, lamba: 2, detay: 45 },
  { ad: 'Orta', dpr: 1.25, golge: 2048, golgeUz: 45, ao: 0, bloom: 1, msaa: 2, isin: 0, uzak: 260, npc: 24, lamba: 4, detay: 70 },
  { ad: 'Yüksek', dpr: 1.5, golge: 2048, golgeUz: 55, ao: 1, bloom: 1, msaa: 4, isin: 1, uzak: 400, npc: 34, lamba: 6, detay: 110 },
  { ad: 'Efsane', dpr: 2, golge: 4096, golgeUz: 70, ao: 1, bloom: 1, msaa: 4, isin: 1, uzak: 600, npc: 44, lamba: 8, detay: 170 }];
const U = { t: { value: 0 }, islak: { value: 0 }, gece: { value: 0 }, saat: { value: 12 }, yagmur: { value: 0 }, ruzgar: { value: 1 }, gunes: { value: V3(0, 1, 0) } };
const GX = {
  hata: '', q: 1, saat: 18 * 60, hava: 'acik', kapali: 0, ic: false, dprK: 1,
  ac(cv, q) {
    this.cv = cv; let r = null;
    for (const o of [{ antialias: false, powerPreference: 'high-performance' }, { antialias: false }, {}]) { try { r = new T.WebGLRenderer(Object.assign({ canvas: cv, preserveDrawingBuffer: false }, o)); break; } catch (e) { this.hata = e.message; } }
    if (!r) throw Error('WebGL açılamadı'); this.r = r; this.gl2 = !!r.capabilities.isWebGL2 || parseInt(T.REVISION) > 162;
    r.outputColorSpace = T.SRGBColorSpace; r.toneMapping = T.ACESFilmicToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.info.autoReset = false;
    this.sc = new T.Scene(); this.cam = new T.PerspectiveCamera(55, 1, .08, 900); this.sc.fog = new T.FogExp2(0xc8b8a8, .003);
    const g = this.gun = new T.DirectionalLight(0xffffff, 3); g.castShadow = true; g.shadow.bias = -.0004; g.shadow.normalBias = .03; this.sc.add(g, g.target);
    this.hem = new T.HemisphereLight(0xbcd4ff, 0x6b5a48, .5); this.sc.add(this.hem); this.gokKur(); this.kalite(q); this.lambalar = []; addEventListener('resize', () => this.boy()); this.boy();
  },
  gokKur() {
    this.gu = { ust: { value: COL('#3a6fc0') }, alt: { value: COL('#cfe0f0') }, gc: { value: COL('#fff0d0') }, gyon: { value: V3(0, 1, 0) }, t: U.t, bulut: { value: .4 }, bc: { value: COL('#ffffff') }, gece: U.gece, ay: { value: V3(.3, .7, -.4) } };
    const m = new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, fog: false, uniforms: this.gu, vertexShader: 'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
      fragmentShader: `varying vec3 d;uniform vec3 ust,alt,gc,gyon,bc,ay;uniform float t,bulut,gece;
      float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
      float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+vec2(1.7,9.2);a*=.5;}return s;}
      void main(){vec3 v=normalize(d);float y=max(v.y,0.),sd=max(dot(v,gyon),0.);vec3 c=mix(alt,ust,pow(y,.48));c=mix(c,gc,(pow(sd,7.)*.42+pow(sd,60.)*.5)*(1.-gece)*(1.-smoothstep(.0,.75,y)*.4));
      c+=gc*(smoothstep(.99955,.99985,sd)*26.+pow(sd,900.)*2.2)*step(-.02,v.y)*(1.-bulut*.8)*(1.-gece);
      if(gece>.05){vec2 q=v.xz/(1.+v.y)*130.;vec2 iq=floor(q);float s=h(iq);float r=length(fract(q)-.5-.3*(vec2(h(iq+7.),h(iq+3.))-.5));c+=step(.972,s)*smoothstep(.13,.0,r)*(.5+.5*sin(t*2.+s*900.))*gece*smoothstep(0.,.25,v.y)*1.4*(1.-bulut);
        float md=dot(v,normalize(ay));c+=vec3(.95,.97,1.)*smoothstep(.99935,.9995,md)*(1.6+n(v.xy*60.)*1.2)*gece;c+=vec3(.25,.3,.45)*pow(max(md,0.),180.)*gece*.5;}
      if(v.y>.015){vec2 p=v.xz/(v.y+.12)*1.15+vec2(t*.006,t*.002);float f=fb(p),e=1.-bulut;float k=smoothstep(e*.78,e*.78+.34,f);float g=fb(p+gyon.xz*.12);vec3 b=mix(bc*1.12,bc*.52,smoothstep(.2,.95,k*g*1.5));b+=gc*pow(sd,5.)*.75*(1.-k*.6)*(1.-gece);c=mix(c,b,k*smoothstep(.015,.17,v.y)*.94);}
      gl_FragColor=vec4(c,1.);}` });
    this.gok = new T.Mesh(new T.SphereGeometry(1, 48, 24), m); this.gok.frustumCulled = false; this.gok.renderOrder = -10; this.sc.add(this.gok);
    this.es = new T.Scene(); const g2 = new T.Mesh(this.gok.geometry, m); g2.frustumCulled = false; this.es.add(g2); const yr = new T.Mesh(new T.CircleGeometry(60, 24), this.yerE = new T.MeshBasicMaterial({ color: '#6a6055' })); yr.rotation.x = -PI / 2; yr.position.y = -3; this.es.add(yr); this.pm = new T.PMREMGenerator(this.r); this.envT = -999;
  },
  kalite(q) {
    this.q = q; const K = this.K = KAL[q]; const s = this.gun.shadow; if (s.map) { s.map.dispose(); s.map = null; } s.mapSize.set(K.golge, K.golge); const c = s.camera, d = K.golgeUz; c.left = -d; c.right = d; c.top = d; c.bottom = -d; c.near = 1; c.far = 260; c.updateProjectionMatrix(); s.radius = 2.2; this.cam.far = K.uzak * 1.5; this.cam.updateProjectionMatrix();
    if (this.cmp) { this.cmp.dispose(); this.cmp = null; }
    if (K.bloom && this.gl2) {
      const rt = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: K.msaa }); const c = this.cmp = new T.EffectComposer(this.r, rt); c.addPass(this.pR = new T.RenderPass(this.sc, this.cam));
      if (K.ao) { const a = this.pA = new T.GTAOPass(this.sc, this.cam, 4, 4); a.updateGtaoMaterial({ radius: .55, distanceExponent: 1.4, thickness: 1, scale: 1.15, samples: q > 2 ? 16 : 8, distanceFallOff: 1, screenSpaceRadius: false }); a.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 5, radiusExponent: 1, rings: 2, samples: 8 }); a.blendIntensity = .95; c.addPass(a); } else this.pA = null;
      c.addPass(this.pB = new T.UnrealBloomPass(new T.Vector2(4, 4), .28, .55, 1.0));
      { const m = this.pB.materialHighPassFilter, f = m.fragmentShader; m.fragmentShader = f.replace(/vec4 texel = texture2D\(\s*tDiffuse,\s*vUv\s*\);/, 'vec4 texel = texture2D( tDiffuse, vUv ); if(!(texel.r+texel.g+texel.b>=0.&&texel.r+texel.g+texel.b<1e4))texel=vec4(0.,0.,0.,1.);'); if (m.fragmentShader === f) console.warn('parlama koruması eklenemedi'); m.needsUpdate = true; }
      c.addPass(this.pS = new T.ShaderPass({ uniforms: { tDiffuse: { value: null }, gp: { value: new T.Vector3(.5, .5, 0) }, t: U.t, isin: { value: 0 }, filtre: { value: 0 }, vin: { value: .32 }, renk: { value: COL('#ffd9a8') }, doy: { value: 1.0 } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
        fragmentShader: `varying vec2 v;uniform sampler2D tDiffuse;uniform vec3 gp,renk;uniform float t,isin,vin,doy;
        float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
        void main(){vec3 c=texture2D(tDiffuse,v).rgb;if(isin>.01&&gp.z>0.){vec2 d=(gp.xy-v)/26.;vec2 p=v+d*h(v+t);float s=0.,w=1.;for(int i=0;i<24;i++){vec3 q=texture2D(tDiffuse,clamp(p,0.,1.)).rgb;s+=smoothstep(.9,2.6,dot(q,vec3(.3,.6,.1)))*w;w*=.955;p+=d;}c+=renk*s*isin*.030*smoothstep(1.1,.1,length(gp.xy-v));}
        float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,doy);c=mix(c*vec3(.96,1.,1.05),c*vec3(1.05,1.,.95),smoothstep(.05,.8,l));vec2 q=v-.5;c*=1.-vin*smoothstep(.25,.85,length(q)*1.15);c*=1.+(h(v*913.+fract(t))-.5)*.035;gl_FragColor=vec4(c,1.);}` }));
      c.addPass(new T.OutputPass());
    }
    this.boy();
  },
  boy() { const w = innerWidth, h = innerHeight; if (!this.r) return; const d = Math.min(devicePixelRatio || 1, this.K.dpr) * this.dprK; this.r.setPixelRatio(d); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); if (this.cmp) { this.cmp.setPixelRatio(d); this.cmp.setSize(w, h); } },
  // saat (dakika) ve havaya göre renkler
  zaman(dk, hava, merkez, dt) {
    const s = dk / 60, a = (s - 6.2) / 13.6 * PI, yk = Math.sin(a), gz = s > 5.4 && s < 20.6; const g = yum(.10, -.10, yk) * 1; const hedefK = { acik: .26, bulutlu: .62, yagmur: .92, sis: .75 }[hava] ?? .3; this.kapali = yak(this.kapali, hedefK, dt > .5 ? 99 : .4, dt); const k = this.kapali, kp = yum(.55, .95, k);
    const yon = V3(Math.cos(a) * .86, Math.max(yk, -.3) * .95 + .02, .42 + .1 * Math.cos(a)).normalize(); U.gunes.value.copy(yon); const alc = yum(.60, .04, yk) * (1 - g), P = this.gu;
    const kar3 = (gun, batim, gece) => COL(gun).lerp(COL(batim), alc).lerp(COL(gece), g);
    P.ust.value = kar3('#2f63b8', '#4a5f9e', '#0c1430').lerp(kar3('#7d8894', '#6d6c78', '#0c1018'), kp); P.alt.value = kar3('#b9d3ea', '#ffa552', '#253055').lerp(kar3('#a9b0b6', '#a58f86', '#171c26'), kp); P.gc.value = kar3('#fff2d8', '#ffa040', '#1a2038').multiplyScalar(1 - kp * .8); P.bc.value = kar3('#ffffff', '#ffc9a0', '#1c2236').multiplyScalar(ara(1, .62, kp)); P.gyon.value.copy(yon); P.bulut.value = k; U.gece.value = g; this.g = g; this.alc = alc;
    const ayY = V3(-.35, .75, .5).normalize(); P.ay.value.copy(ayY); const L = this.gun, ly = g > .55 ? ayY : V3(yon.x, Math.max(yon.y, .13), yon.z).normalize(); L.color = g > .55 ? COL('#8fa8e0') : COL('#fff1dc').lerp(COL('#ff9d52'), alc); L.intensity = (g > .55 ? .9 * yum(.55, 1, g) : ara(3.5, 2.9, alc) * (1 - yum(0, .55, g))) * (1 - kp * .82);
    const d = this.K.golgeUz, tx = d * 2 / this.K.golge * 4; const mx = Math.round(merkez.x / tx) * tx, mz = Math.round(merkez.z / tx) * tx; L.target.position.set(mx, merkez.y, mz); L.position.copy(ly).multiplyScalar(120).add(L.target.position); L.target.updateMatrixWorld();
    this.hem.color = kar3('#cfdcf2', '#d8b09c', '#4a5a90'); this.hem.groundColor = kar3('#7a6a56', '#6e4f3c', '#262a3c'); this.hem.intensity = ara(1.75, 3.4, g); const f = this.sc.fog; f.color = P.alt.value.clone().lerp(P.ust.value, .22); f.density = (hava === 'sis' ? .016 : hava === 'yagmur' ? .0062 : .0021) * (1 + alc * .5); this.r.toneMappingExposure = ara(ara(1.0, 1.12, alc), 1.55, g) * (1 + kp * .12);
    this.gok.scale.setScalar(1); if (Math.abs(dk - this.envT) > 12 || Math.abs(k - this.envK) > .12) { this.envT = dk; this.envK = k; this.yerE.color = this.hem.groundColor.clone().multiplyScalar(ara(.75, .3, g)); const e = this.pm.fromScene(this.es, .02, .1, 100); if (this.env) this.env.dispose(); this.env = e; this.sc.environment = e.texture; this.sc.environmentIntensity = 1; }
    this.sc.environmentIntensity = ara(.95, 1.9, g);
    if (this.pS) { const v = yon.clone().multiplyScalar(400).add(this.cam.position).project(this.cam); this.pS.uniforms.gp.value.set(v.x * .5 + .5, v.y * .5 + .5, v.z < 1 ? 1 : 0); this.pS.uniforms.isin.value = this.K.isin * (1 - g) * (1 - kp) * ara(.35, 1, alc); this.pB.strength = ara(.20, .5, g); this.pB.threshold = ara(1.25, .9, g); }
  },
  ciz() { { const g = this.r.shadowMap; g.autoUpdate = this.q > 1; if (!g.autoUpdate) { this.gk = (this.gk || 0) + 1; if (this.gk % (this.q ? 2 : 3) === 1) g.needsUpdate = true; } } this.r.info.reset(); const s = this.gok.visible; if (this.cmp) this.cmp.render(); else this.r.render(this.sc, this.cam); },
};
const GURULTU = `float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
