// Garaj parçaları. Normalize edilmiş biçimler otomobiller arasında ortaktır.
const ATO_KIT = {
  cache: new Map(),
  mal: {},
  lastik(tip) {
    if (this.cache.has(tip)) return this.cache.get(tip);
    const init=tip==='d'?.66:.74, profil=[[-.415,init],[-.489,init+.03],[-.505,.826],[-.496,.886]];
    // İç ve dış omuzlar, dört su kanalı, bombeli taban ve iki yanak kabartması.
    for(const x of [-.46,-.42,-.385,-.336,-.286,-.245,-.219,-.17,-.116,-.073,-.047,0,.047,.073,.116,.17,.219,.245,.286,.336,.385,.42,.46]){
      const d=Math.abs(x),r=1-.048*(d/.46)**2;
      profil.push([x,r-((d===.245||d===.073)?.038:0)]);
    }
    profil.push([.496,.886],[.505,.864],[.512,.858],[.505,.845],[.506,.827],[.501,init+.043],[.46,init]);
    const g=new T.LatheGeometry(profil.map(([x,r])=>new T.Vector2(r,x)),52);
    g.rotateZ(-PI/2);
    this.cache.set(tip,g);
    return g;
  },
  band() {
    if(this.mal.band)return this.mal.band;
    const m=AM.rubber.clone();
    m.onBeforeCompile=s=>{
      s.vertexShader='varying vec3 tp;\n'+s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n tp=position;');
      s.fragmentShader='varying vec3 tp;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
      float phi=atan(tp.z,tp.y), w=abs(tp.x);
      float l=phi*9.5492966-w*1.08;
      float t=abs(fract(l)-.5), px=fwidth(l);
      float tread=(1.-smoothstep(.038,.041+px,t))*(1.-smoothstep(.3,.92,px))*smoothstep(.135,.38,w)*(1.-smoothstep(.48,.493,w));
      float groove=1.-smoothstep(.009,.033,min(abs(w-.245),abs(w-.073)));
      diffuseColor.rgb*=1.51-.89*max(tread,groove);`);
    };
    return this.mal.band=m;
  },
  // Her profil bir dizi kesitten oluşur. Kanadın orta kısmı daha ince.
  kanat(kademe) {
    const key='wing'+kademe;
    if(this.cache.has(key))return this.cache.get(key);
    const P=[], F=[], pro=[[-.5,-.005],[-.23,-.019],[.29,-.013],[.49,.001],[.5,.009],[.38,.021],[.04,.028],[-.31,.013]];
    for(let i=0;i<=32;i++){
      const u=i/16-1, q=u*u;
      for(const [a,h] of pro)P.push(.5*u, h+(kademe===1?.029:.046)*q, a*(kademe===1?.184:.274)-.041*q);
      if(i)for(let j=0;j<8;j++){
        const a=i*8+j, b=i*8+(j+1)%8;
        F.push(a-8,a,b,b,b-8,a-8);
      }
    }
    for(let j=1;j<7;j++)F.push(0,j,j+1,256,257+j,256+j);
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(F);g.computeVertexNormals();
    this.cache.set(key,g);return g;
  },
  kapak(){
    if(!this.end){
      const a=new T.Shape();
      a.moveTo(-.164,-.032);a.quadraticCurveTo(-.19,.064,-.118,.105);
      a.lineTo(.065,.1);a.lineTo(.157,.048);a.lineTo(.122,-.036);a.closePath();
      this.end=new T.ExtrudeGeometry(a,{depth:.007,bevelThickness:.002,bevelSize:.003,bevelSegments:2,curveSegments:5});
      this.end.rotateY(PI/2);
    }
    return this.end;
  },
  cikis(k) {
    const key='pipe'+k;
    if(!this.cache.has(key)){
      const r=[0,.035,.05,.07][k];
      const p=[[-.13,.63],[-.047,.66],[-.015,.96],[.014,1],[.15,1],[.166,.96],[.168,.86],[.161,.79],[.04,.8]];
      const g=new T.LatheGeometry(p.map(([z,a])=>new T.Vector2(r*a,z)),28);
      g.rotateX(-PI/2);this.cache.set(key,g);
    }
    return this.cache.get(key);
  },
  ekle(car) {
    const {S,mod}=car;
    const add=(g,m,x,y,z)=>{
      const mesh=new T.Mesh(g,m);mesh.position.set(x,y,z);
      mesh.castShadow=mesh.receiveShadow=true;car.gv.add(mesh);return mesh;
    };
    if(mod.spoiler){
      const high=mod.spoiler>1,w=S.W*(high?.89:.81),h=high?.263:.061;
      const z=-S.Lr+.17,y=S.deck+h;
      this.mount ||= new T.BoxGeometry();
      const main=add(this.kanat(mod.spoiler),high?AM.carbon:car.bm,0,y,z);
      main.scale.x=w;
      for(const side of [-1,1]){
        const x=side*w*.32;
        const a=add(this.mount,AM.trim,x,y-h/2-.009,z);
        a.scale.set(.023,h+.068,.086);a.rotation.x=-.24;
        add(this.mount,AM.steel,x,S.deck+.006,z+.023).scale.set(.083,.024,.17);
        if(high)add(this.kapak(),AM.carbon,side*w*.5,y,z-.04);
      }
    }
    if(mod.egzoz){
      this.back ||= new T.CircleGeometry(1,28).rotateY(PI);
      for(const [u,h] of S.ex?.length?S.ex:[[.45,.2]]){
        const r=[0,.035,.05,.07][mod.egzoz], z=-S.Lr-.015;
        add(this.cikis(mod.egzoz),AM.chrome,-u,h,z);
        add(this.back,AM.dark,-u,h,z-.041).scale.setScalar(r*.817);
      }
    }
  }
};
