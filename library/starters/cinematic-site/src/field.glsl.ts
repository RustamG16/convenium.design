export const vert = /* glsl */`
varying vec2 vUv;
void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }
`
export const frag = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform float uTime, uFlow, uPush, uIntro;
uniform vec2 uRes, uMouse;

const vec3 ABYSS = vec3(0.0824,0.0902,0.1098);
const vec3 DEEP  = vec3(0.1490,0.1647,0.2000);
const vec3 SEA   = vec3(0.3569,0.3922,0.4588);
const vec3 ACC   = vec3(0.7059,0.3255,0.1647);
const vec3 MIST  = vec3(0.8863,0.8863,0.8784);

float hash(vec2 p){ p = fract(p*vec2(123.34,456.21)); p += dot(p,p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){
  vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x), mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x), f.y);
}
float fbm(vec2 p){ float a=.5, s=0.; mat2 m=mat2(1.6,1.2,-1.2,1.6); for(int i=0;i<5;i++){ s+=a*noise(p); p=m*p; a*=.5; } return s; }

// scalar field that defines every stratum: diagonal coordinate warped by flowing noise
float field(vec2 uv, float t, out float w){
  vec2 q = vec2(fbm(uv*1.5+vec2(t,0.)), fbm(uv*1.5+vec2(5.2,1.3)-vec2(0.,t)));
  w = fbm(uv*1.2 + 1.9*q + vec2(1.7,9.2) + t*.6);
  float ang = -0.52;
  vec2 d = mat2(cos(ang),-sin(ang),sin(ang),cos(ang)) * uv;
  return d.y + (w-.5)*0.62 + (q.x-.5)*0.12 + uFlow*d.x*0.34;
}

void main(){
  vec2 uv = (vUv-.5)*vec2(uRes.x/uRes.y,1.);
  float zoom = 1.0 - 0.42*uPush;
  vec2 p = uv*zoom*1.15 + uMouse*0.018;
  float t = uTime*0.028;
  float w;
  float s = field(p, t, w);

  // band layout across s; they part as the scene flows
  float cW = -0.27 - 0.12*uFlow, wW = 0.046 + 0.05*uFlow;
  float cR =  0.27 + 0.13*uFlow, wR = 0.055 + 0.05*uFlow;
  float dW = abs(s-cW) - wW;
  float dR = abs(s-cR) - wR;

  // teal strata
  float h = s*9.0 + w*2.6;
  float lvl = floor(h), fr = fract(h);
  float tone = hash(vec2(lvl, 3.7));
  float prox = exp(-abs(s-(cW+cR)*.5)*2.6);          // lighter near the bands
  float depth = smoothstep(-0.55, 0.55, s);
  vec3 teal = mix(ABYSS, DEEP, clamp(0.25+0.65*tone*(1.0-depth*0.3)+prox*0.4,0.,1.));
  teal = mix(teal, SEA, clamp(smoothstep(0.55,1.0,tone)*prox*1.1,0.,1.)*0.85);
  teal = mix(teal, ABYSS, smoothstep(0.35,0.9,depth)*0.5 + smoothstep(-0.2,-0.7,s)*0.2);
  float shade = 0.80 + 0.30*smoothstep(0.0,1.0,fr);
  float edge = smoothstep(0.0,0.07,fr);
  float rim  = smoothstep(0.93,1.0,fr)*0.22;
  teal *= shade*mix(0.62,1.0,edge);
  teal += SEA*rim*0.5;
  float fine = smoothstep(0.46,0.5,abs(fract(h*3.0)-0.5));
  teal += fine*0.012;

  // layered drop shadows around bands
  float shd = mix(0.45,1.0,smoothstep(0.0,0.11,min(dW,dR)));
  teal *= shd;

  vec3 col = teal;

  // white band: paper-like, faint strata
  float inW = 1.0 - smoothstep(-0.004,0.004,dW);
  vec3 wc = mix(MIST, MIST*0.88+SEA*0.08, smoothstep(-wW,wW,s-cW)*0.7);
  wc *= 0.97 + 0.07*smoothstep(0.2,0.8,fract(h*2.0+0.3));
  wc = mix(wc, SEA, smoothstep(-0.012,0.0,dW)*0.16);
  col = mix(col, wc, inW);

  // red band: lacquer, deeper at the edge
  float inR = 1.0 - smoothstep(-0.004,0.004,dR);
  vec3 rc = mix(ACC*1.18, ACC*0.62, smoothstep(-wR,0.0,dR)*0.9);
  rc *= 0.9 + 0.12*smoothstep(0.0,1.0,fract(h*1.6));
  rc += vec3(0.07,0.02,0.015)*smoothstep(0.012,0.0,abs(dR+0.006));
  col = mix(col, rc, inR);

  // tiny boat on the water, drifting along the strata
  vec2 bp = vec2(0.40 - 0.03*sin(uTime*0.11), -0.30 + 0.012*cos(uTime*0.17));
  vec2 bq = (uv*zoom*1.15) - bp;
  float ba = -0.52 + 0.10*sin(uTime*0.2);
  vec2 br = mat2(cos(ba),sin(ba),-sin(ba),cos(ba))*bq;
  float hull = length(vec2(br.x/0.026, br.y/0.0062)) - 1.0;
  float boat = 1.0 - smoothstep(0.0,0.12,hull);
  float along = -br.x;
  float wake = smoothstep(0.0,0.015,along)*exp(-along*16.0)*(1.0-smoothstep(0.0,1.0,abs(br.y)/(0.003+along*0.2)))*0.35;
  col = mix(col, col*0.45, (1.0-smoothstep(0.0,0.03,length(bq-vec2(0.002,-0.005))-0.014))*0.7);
  col += MIST*wake*0.55;
  col = mix(col, MIST, boat);
  float cab = 1.0 - smoothstep(0.0,0.2,length(vec2((br.x+0.004)/0.007,br.y/0.0034))-1.0);
  col = mix(col, ABYSS, cab*boat*0.85);

  // legibility: local darkening centred on the headline + vignette (no box)
  float c = length(uv*vec2(0.62,1.2)+vec2(0.0,0.02));
  col *= 1.0 - (1.0-uPush)*0.7*exp(-c*c*2.2);
  float vg = smoothstep(1.15,0.2,length(uv*vec2(0.8,1.0)));
  col *= mix(0.72,1.0,vg);

  // grain
  float gr = hash(gl_FragCoord.xy + fract(uTime)*91.7)-0.5;
  col += gr*0.045;
  col = mix(ABYSS, col, uIntro);
  gl_FragColor = vec4(col,1.0);
}
`
