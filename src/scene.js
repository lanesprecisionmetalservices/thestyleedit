/* The Style Edit — studio still-life hero.
   A ray-marched 3D scene (no libraries): ivory cyclorama, sculptural objects, warm key light
   with soft shadows, sky fill and bounce. One arrangement per showcase (data-scene 0–5).
   Scales its resolution to keep the frame rate smooth, pauses off-screen, and renders a
   single still frame for reduced-motion users and share-image capture (?og). */
(function () {
  var cv = document.querySelector('canvas[data-scene]');
  if (!cv) return;
  var root = document.documentElement;
  var gl = null;
  try { gl = cv.getContext('webgl', { antialias: false, alpha: false, depth: false, powerPreference: 'high-performance' }); } catch (e) {}
  if (!gl) { root.classList.add('no-gl'); return; }

  var SCENE = parseInt(cv.getAttribute('data-scene') || '0', 10) || 0;
  var OG = /[?&]og\b/.test(location.search);
  var STILL = OG || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  var MOBILE = matchMedia('(max-width: 720px), (pointer: coarse)').matches;

  var VS = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  var FS = [
    '#ifdef GL_FRAGMENT_PRECISION_HIGH', 'precision highp float;', '#else', 'precision mediump float;', '#endif',
    '#define SCENE ' + SCENE,
    'uniform vec2 uRes;uniform float uT;uniform float uIntro;uniform vec2 uM;uniform vec2 uShift;uniform float uDist;uniform float uScroll;',
    'mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}',
    'float sdBox(vec3 p,vec3 b){vec3 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.);}',
    'float sdRBox(vec3 p,vec3 b,float r){return sdBox(p,b-r)-r;}',
    'float sdRCyl(vec3 p,float r,float h,float rr){vec2 d=vec2(length(p.xz)-r+rr,abs(p.y)-h+rr);return min(max(d.x,d.y),0.)+length(max(d,0.))-rr;}',
    'float sdTorus(vec3 p,vec2 t){vec2 q=vec2(length(p.xz)-t.x,p.y);return length(q)-t.y;}',
    'float sdEll(vec3 p,vec3 r){float k0=length(p/r);float k1=length(p/(r*r));return k0*(k0-1.)/k1;}',
    'float smin(float a,float b,float k){float h=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,h)-k*h*(1.-h);}',
    // upright ring in the xy-plane
    'float ringXY(vec3 p,float R,float r){return sdTorus(vec3(p.x,p.z,p.y),vec2(R,r));}',
    // architectural arch: slab with a round-topped opening
    'float sdArch(vec3 p,float w,float h,float t){',
    '  float slab=sdRBox(p-vec3(0.,h*.5,0.),vec3(w*.5,h*.5,t),.02);',
    '  float iw=w*.5-.16;float ih=h-.16-iw;',
    '  float hb=sdBox(p-vec3(0.,ih*.5-.05,0.),vec3(iw,ih*.5+.05,t+.1));',
    '  float hc=max(length(vec2(p.x,p.y-ih))-iw,abs(p.z)-t-.1);',
    '  return max(slab,-min(hb,hc));}',
    // ivory cyclorama: floor + back wall joined by a rounded cove
    'float stage(vec3 p){vec2 q=vec2(p.y,p.z+2.2);float R=1.3;',
    '  if(q.x<R&&q.y<R)return R-length(q-vec2(R));return min(q.x,q.y);}',
    'vec2 U(vec2 a,vec2 b){return a.x<b.x?a:b;}',
    'vec2 map(vec3 p){',
    '  vec2 r=vec2(stage(p),0.);vec3 q;float bob=.025*sin(uT*.7);',
    '#if SCENE==1',
    '  r=U(r,vec2(sdArch(p-vec3(-1.05,0.,-1.0),1.05,2.05,.08),1.));',
    '  r=U(r,vec2(sdArch(p-vec3(-.05,0.,-1.45),1.05,2.05,.08),1.));',
    '  r=U(r,vec2(sdArch(p-vec3(.95,0.,-1.9),1.05,2.05,.08),2.));',
    '  r=U(r,vec2(sdRCyl(p-vec3(.6,.85,.25),.17,.85,.17),3.));',
    '  r=U(r,vec2(sdRBox(p-vec3(-.3,.13,.45),vec3(.38,.13,.26),.025),2.));',
    '  r=U(r,vec2(length(p-vec3(-.3,.26+.17+bob,.45))-.17,1.));',
    '#elif SCENE==2',
    '  r=U(r,vec2(sdArch(p-vec3(-.25,0.,-1.4),1.6,2.4,.09),1.));',
    '  r=U(r,vec2(sdRCyl(p-vec3(.4,.06,.05),.75,.06,.02),2.));',
    '  q=p-vec3(.45,.12,.0);r=U(r,vec2(smin(length(q-vec3(0.,.3,0.))-.3,sdRCyl(q-vec3(0.,.72,0.),.09,.2,.02),.12),3.));',
    '  q=p-vec3(-.7,.12,.3);q.xz*=rot(.25);r=U(r,vec2(sdRBox(q,vec3(.42,.12,.3),.02),1.));',
    '  q=p-vec3(-.66,.33,.32);q.xz*=rot(-.12);r=U(r,vec2(sdRBox(q,vec3(.34,.09,.24),.02),2.));',
    '  q=p-vec3(-.7,.5,.3);q.xz*=rot(.4);r=U(r,vec2(sdRBox(q,vec3(.26,.08,.2),.02),1.));',
    '  r=U(r,vec2(length(p-vec3(-.68,.58+.1+bob*.5,.3))-.1,4.));',
    '#elif SCENE==3',
    '  r=U(r,vec2(sdRBox(p-vec3(0.,.3,0.),vec3(.75,.3,.45),.03),1.));',
    '  q=p-vec3(-.22,.6+.3,0.);q.xz*=rot(.55);r=U(r,vec2(ringXY(q,.27,.035),4.));',
    '  r=U(r,vec2(sdTorus(p-vec3(.28,.6+.035,.12),vec2(.2,.035)),4.));',
    '  q=p-vec3(.2,.6+.2,-.18);q.xz*=rot(-.3);q.xy*=rot(.35);r=U(r,vec2(ringXY(q,.18,.03),4.));',
    '  r=U(r,vec2(length(p-vec3(.5,.6+.11,-.2))-.11,1.));',
    '  r=U(r,vec2(length(p-vec3(-1.15,.55+bob,-.9))-.55,3.));',
    '  r=U(r,vec2(sdArch(p-vec3(.4,0.,-1.6),1.4,2.3,.09),2.));',
    '#elif SCENE==4',
    '  r=U(r,vec2(sdArch(p-vec3(.1,0.,-1.5),1.6,2.4,.09),1.));',
    '  r=U(r,vec2(sdRCyl(p-vec3(-.38,.5,0.),.2,.5,.05),1.));',
    '  r=U(r,vec2(sdRCyl(p-vec3(-.38,1.06,0.),.075,.07,.02),4.));',
    '  r=U(r,vec2(sdRCyl(p-vec3(.14,.34,.18),.24,.34,.09),2.));',
    '  r=U(r,vec2(sdRCyl(p-vec3(.14,.73,.18),.1,.05,.02),1.));',
    '  r=U(r,vec2(sdRCyl(p-vec3(.66,.17,-.1),.3,.17,.05),3.));',
    '  r=U(r,vec2(sdEll(p-vec3(-.02,.06,.62),vec3(.16,.06,.11)),2.));',
    '  r=U(r,vec2(sdEll(p-vec3(.3,.05,.68),vec3(.11,.05,.08)),1.));',
    '#elif SCENE==5',
    '  r=U(r,vec2(sdRCyl(p-vec3(0.,.05,0.),.85,.05,.02),1.));',
    '  r=U(r,vec2(sdEll(p-vec3(0.,.24,0.),vec3(.46,.14,.38)),2.));',
    '  r=U(r,vec2(sdEll(p-vec3(.03,.47,0.),vec3(.34,.11,.29)),1.));',
    '  r=U(r,vec2(sdEll(p-vec3(-.02,.66,.01),vec3(.24,.09,.21)),3.));',
    '  r=U(r,vec2(sdEll(p-vec3(.01,.81,0.),vec3(.15,.07,.13)),1.));',
    '  r=U(r,vec2(length(p-vec3(1.15,1.05+bob,-1.25))-.6,1.));',
    '  r=U(r,vec2(sdArch(p-vec3(-.9,0.,-1.4),1.2,2.2,.09),2.));',
    '#else',
    '  r=U(r,vec2(sdArch(p-vec3(-.15,0.,-1.3),1.5,2.35,.09),1.));',
    '  r=U(r,vec2(sdRCyl(p-vec3(.55,.55,-.15),.42,.55,.03),1.));',
    '  r=U(r,vec2(length(p-vec3(.55,1.1+.36+bob,-.15))-.36,3.));',
    '  r=U(r,vec2(sdRBox(p-vec3(-.55,.2,.3),vec3(.5,.2,.32),.03),2.));',
    '  q=p-vec3(-.62,.4+.3+.035,.3);q.xz*=rot(.5);r=U(r,vec2(ringXY(q,.3,.035),4.));',
    '#endif',
    '  return r;}',
    'vec3 nrm(vec3 p){vec2 e=vec2(.0015,-.0015);return normalize(e.xyy*map(p+e.xyy).x+e.yyx*map(p+e.yyx).x+e.yxy*map(p+e.yxy).x+e.xxx*map(p+e.xxx).x);}',
    'float shadow(vec3 ro,vec3 rd){float res=1.,t=.02;for(int i=0;i<40;i++){float h=map(ro+rd*t).x;res=min(res,9.*h/t);t+=clamp(h,.02,.3);if(res<.003||t>7.)break;}return clamp(res,0.,1.);}',
    'float occl(vec3 p,vec3 n){float o=0.,s=1.;for(int i=0;i<5;i++){float h=.012+.13*float(i)/4.;o+=(h-map(p+n*h).x)*s;s*=.85;}return clamp(1.-2.2*o,0.,1.);}',
    'vec3 albedo(float m){if(m<.5)return vec3(.94,.91,.87);if(m<1.5)return vec3(.9,.87,.82);if(m<2.5)return vec3(.82,.74,.64);if(m<3.5)return vec3(.6,.27,.15);return vec3(.78,.55,.26);}',
    'void main(){',
    '  vec2 uv=(gl_FragCoord.xy-.5*uRes)/uRes.y;',
    '  float ang=-.28+.1*sin(uT*.05)+uM.x*.1;',
    '  vec3 ta=vec3(0.,.78+uShift.y,0.);',
    '  vec3 ro=ta+vec3(sin(ang)*uDist,.95+uM.y*.12-uScroll*.35,cos(ang)*uDist);',
    '  vec3 cw=normalize(ta-ro);vec3 cu=normalize(cross(cw,vec3(0.,1.,0.)));vec3 cv=cross(cu,cw);',
    '  ro+=cu*uShift.x;',
    '  vec3 rd=normalize(uv.x*cu+uv.y*cv+1.9*cw);',
    '  vec3 bg=vec3(.955,.935,.905);',
    '  float t=.05;vec2 h=vec2(1.);',
    '  for(int i=0;i<160;i++){h=map(ro+rd*t);if(h.x<.0006*t||t>18.)break;t+=h.x*.92;}',
    '  vec3 col=bg;',
    '  if(t<18.&&h.x<.02){',
    '    vec3 p=ro+rd*t;vec3 n=nrm(p);float m=h.y;',
    '    float sweep=.22*sin(uT*.09);',
    '    vec3 L=normalize(vec3(-.62+sweep,.78,.52));',
    '    float key=smoothstep(0.,1.,uIntro);',
    '    float dif=clamp(dot(n,L),0.,1.);float sh=dif>0.?shadow(p+n*.002,L):0.;',
    '    float ao=occl(p,n);',
    '    float sky=clamp(.5+.5*n.y,0.,1.);',
    '    float bou=clamp(.5-.5*n.y,0.,1.)*clamp(1.-p.y,0.,1.);',
    '    float back=clamp(dot(n,normalize(vec3(.7,.2,-.6))),0.,1.);',
    '    vec3 a=albedo(m);',
    '    vec3 lin=vec3(0.);',
    '    lin+=2.7*dif*sh*vec3(1.,.88,.74)*key;',
    '    lin+=.62*sky*ao*vec3(.78,.82,.9)*(.45+.55*uIntro);',
    '    lin+=.32*bou*ao*vec3(.95,.78,.62);',
    '    lin+=.18*back*ao*vec3(.9,.86,.8);',
    '    col=a*lin;',
    '    vec3 hv=normalize(L-rd);float fre=pow(clamp(1.+dot(n,rd),0.,1.),5.);',
    '    if(m>3.5){',
    '      vec3 rf=reflect(rd,n);float env=mix(.16,1.15,smoothstep(-.35,.55,rf.y));',
    '      col=a*env*ao*(.65+.65*sh*key)+vec3(1.,.93,.8)*pow(clamp(dot(n,hv),0.,1.),80.)*2.2*sh*key+fre*.2*a;',
    '    }else{',
    '      float sp=(m<.5?.05:(m>2.5?.22:.12));',
    '      col+=sp*pow(clamp(dot(n,hv),0.,1.),24.)*dif*sh*key*vec3(1.,.92,.8)+fre*.04*ao;',
    '    }',
    '    col=mix(col,bg,1.-exp(-.00022*t*t*t));',
    '  }',
    '  col=1.-exp(-col*1.32);',
    '  col=pow(col,vec3(.4545));',
    '  vec2 q=gl_FragCoord.xy/uRes;col*=.94+.06*pow(16.*q.x*q.y*(1.-q.x)*(1.-q.y),.18);',
    '  col+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233))+uT)*43758.5453)-.5)*.012;',
    '  gl_FragColor=vec4(col,1.);}'
  ].join('\n');

  function sh(type, src) {
    var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) { console.warn(gl.getShaderInfoLog(s)); return null; }
    return s;
  }
  var vs = sh(gl.VERTEX_SHADER, VS), fs = sh(gl.FRAGMENT_SHADER, FS);
  if (!vs || !fs) { root.classList.add('no-gl'); return; }
  var pr = gl.createProgram(); gl.attachShader(pr, vs); gl.attachShader(pr, fs); gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) { root.classList.add('no-gl'); return; }
  gl.useProgram(pr);
  var buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  var loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  var U = {}; ['uRes', 'uT', 'uIntro', 'uM', 'uShift', 'uDist', 'uScroll'].forEach(function (n) { U[n] = gl.getUniformLocation(pr, n); });

  var dpr = OG ? 2 : Math.min(window.devicePixelRatio || 1, 1.5);
  var scale = OG ? 1 : (MOBILE ? 0.55 : 0.8);
  var shift = [0, 0], dist = 4.3;

  function layout() {
    var w = cv.clientWidth || 1, h = cv.clientHeight || 1, asp = w / h;
    var side = cv.getAttribute('data-compose') || 'right';
    var extra = parseFloat(cv.getAttribute('data-shift') || '0') || 0;
    if (asp > 1.15) { shift = [(side === 'center' ? 0 : -Math.min(2.1, (asp - 1) * 1.55)) + extra, 0]; dist = 6.3; }
    else { var k = 1.15 - asp; shift = [0, k * 1.55]; dist = 6.3 + k * 9.0; }
  }
  function resize() {
    var w = Math.max(1, Math.round(cv.clientWidth * dpr * scale)), h = Math.max(1, Math.round(cv.clientHeight * dpr * scale));
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; gl.viewport(0, 0, w, h); }
    layout();
  }

  var mouse = [0, 0], mt = [0, 0], scroll = 0;
  if (!MOBILE && !STILL) window.addEventListener('pointermove', function (e) {
    mt[0] = (e.clientX / innerWidth - 0.5) * 2; mt[1] = (e.clientY / innerHeight - 0.5) * -2;
  }, { passive: true });

  var start = performance.now(), last = start, running = !STILL, frames = 0, acc = 0, shown = false;
  function draw(now) {
    var t = STILL ? 9.0 : (now - start) / 1000;
    var intro = STILL ? 1 : Math.min(1, (now - start) / 2200);
    mouse[0] += (mt[0] - mouse[0]) * 0.05; mouse[1] += (mt[1] - mouse[1]) * 0.05;
    var r = cv.getBoundingClientRect();
    scroll = STILL ? 0 : Math.max(0, Math.min(1, -r.top / Math.max(1, r.height)));
    gl.uniform2f(U.uRes, cv.width, cv.height); gl.uniform1f(U.uT, t); gl.uniform1f(U.uIntro, intro);
    gl.uniform2f(U.uM, mouse[0], mouse[1]); gl.uniform2f(U.uShift, shift[0], shift[1]);
    gl.uniform1f(U.uDist, dist); gl.uniform1f(U.uScroll, scroll);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (!shown) { shown = true; requestAnimationFrame(function () { cv.classList.add('on'); window.__sceneReady = true; }); }
  }
  function loop(now) {
    if (!running) return;
    var dt = now - last; last = now;
    if (frames > 5 && frames < 400) { acc += dt; if (frames % 30 === 0) { var avg = acc / 30; acc = 0; if (avg > 24 && scale > 0.34) { scale *= 0.85; resize(); } } }
    frames++;
    draw(now);
    requestAnimationFrame(loop);
  }
  resize();
  window.addEventListener('resize', function () { resize(); if (STILL) draw(performance.now()); });
  if (STILL) { draw(performance.now()); return; }
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) {
    var vis = es[0].isIntersecting;
    if (vis && !running && !document.hidden) { running = true; last = performance.now(); requestAnimationFrame(loop); }
    if (!vis) running = false;
  }).observe(cv);
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) running = false; else if (!running) { running = true; last = performance.now(); requestAnimationFrame(loop); }
  });
  requestAnimationFrame(loop);
})();
