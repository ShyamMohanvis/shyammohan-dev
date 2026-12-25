
import { useMemo, useRef, useState, useEffect, useCallback } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { OrbitControls } from '@react-three/drei';
import * as THREE from 'three';
import './city.css';

export const DISTRICTS=[
{id:'civic',name:'Civic Tower',project:'Civic Lens AI',status:'Hackathon project — case study',pos:[-9,0,-6],h:9,color:'#2b4a67',accent:'#57c8dc',problem:'Civic issues are reported through fragmented channels, duplicated, and routed to the wrong department with no visible status.',solution:'Photo reporting with AI-assisted classification, duplicate checks, department routing, human verification for low-confidence reports, and end-to-end status tracking.',architecture:'React client, FastAPI/Node services, PostgreSQL/MongoDB data layer, image classification experimentation (ResNet-50 / EfficientNet-B4), operator dashboards.',stack:'React · FastAPI · PostgreSQL · PyTorch',results:'Second Runner-Up, Global AI Summit Hackathon — Top 3 among 1,000+ teams (team of four). No resolution statistics claimed.',link:null},
{id:'arohi',name:'Arohi Intelligence Centre',project:'Arohi AI',status:'Research prototype — experimental',pos:[0,0,-9],h:7,color:'#24365e',accent:'#8fb7ff',problem:'Conversational AI that is safe, evaluable, and usable on modest hardware is still an open engineering problem.',solution:'Experimental conversational-AI research: speech in/out, safety routing, evaluation harnesses and latency work. Unfinished features are labelled experimental.',architecture:'Prototype services for ASR/TTS, LLM routing, safety checks and offline evaluation. No private source or artifacts are published here.',stack:'Python · LLM APIs · Speech pipelines · Evaluation',results:'Experimental only. No benchmarks are claimed until independently verified.',link:null},
{id:'medi',name:'MediBridge Healthcare Centre',project:'MediBridge AI',status:'Case study — synthetic data only',pos:[9,0,-6],h:8,color:'#274b4f',accent:'#5fd0b7',problem:'Patient records are fragmented across documents and portals, making evidence-grounded review slow.',solution:'Role-based portals, OCR document intake, hybrid RAG (vector + BM25) with source-cited reports, and generic-medicine matching. Demonstration data is synthetic.',architecture:'TypeScript/React portals, Express gateway, private Python FastAPI microservices, Argon2id sessions, RBAC, CSRF checks, STRIDE threat modelling, automated tests.',stack:'TypeScript · React · FastAPI · MongoDB · ChromaDB',results:'Engineering case study from resume-documented work; no clinical outcomes claimed.',link:null},
{id:'anim',name:'AnimationSLM Creative Studio',project:'AnimationSLM',status:'Research prototype — experimental',pos:[-8,0,6],h:6,color:'#4a3358',accent:'#e0a458',problem:'Generating correct, renderable animation code from a prompt is unreliable without evaluation.',solution:'Prototype code-generation experiments for Manim/Remotion with automated rendering checks and evaluation. Research prototype, not a production product.',architecture:'Small-model fine-tuning experiments, code generation, sandboxed rendering and automated evaluation loops.',stack:'Python · Manim · Remotion · Fine-tuning experiments',results:'Experimental only. No training or rendering benchmarks claimed without verification.',link:null},
{id:'hotel',name:'NamasteStay Smart Hotel',project:'NamasteStay',status:'Public repository + live demo',pos:[8,0,6],h:7.5,color:'#5a3d2b',accent:'#f0b35e',problem:'Small hosts need a simple way to publish stays with photos; travellers need honest reviews and clear ownership.',solution:'Full-stack listings platform with authentication, CRUD, image uploads and reviews; AI assistant work documented separately in the resume.',architecture:'Node.js/Express MVC, MongoDB/Mongoose, Passport sessions, Multer + Cloudinary uploads, Joi validation, deployed on Render.',stack:'Node.js · Express · MongoDB · EJS · Cloudinary',results:'Public repository and live deployment. No booking-flow claims beyond what the repo shows.',link:'https://github.com/ShyamMohanvis/NamasteStay'}];

function Windows({w,h,d,night,accent}){const cells=useMemo(()=>{const a=[];for(let y=1;y<h-0.4;y+=0.85)for(let x=-w/2+0.45;x<w/2-0.2;x+=0.7)a.push([x,y,d/2+0.02]);return a;},[w,h,d]);
return <group>{cells.map((p,i)=><mesh key={i} position={p}><planeGeometry args={[0.38,0.5]}/><meshStandardMaterial color={night?(i%3? '#ffd98a':accent):'#9fc6d8'} emissive={night?'#8a5a1a':'#000000'} emissiveIntensity={night?0.9:0} roughness={0.35} metalness={0.1}/></mesh>)}</group>;}

function Building({d,night,selected,hovered,onSelect,onHover}){
 const ref=useRef();useFrame((s)=>{if(ref.current&&selected)ref.current.position.y=Math.sin(s.clock.elapsedTime*2)*0.04;else if(ref.current)ref.current.position.y=0;});
 const w=d.id==='medi'?5:3.6,dep=3.4;
 return <group position={d.pos} ref={ref} onClick={(e)=>{e.stopPropagation();onSelect(d.id);}} onPointerOver={(e)=>{e.stopPropagation();onHover(d.id);document.body.style.cursor='pointer';}} onPointerOut={()=>{onHover(null);document.body.style.cursor='auto';}}>
  <mesh position={[0,0.18,0]} receiveShadow><boxGeometry args={[w+1.6,0.36,dep+1.6]}/><meshStandardMaterial color="#1c2733" roughness={0.9}/></mesh>
  <mesh position={[0,d.h/2+0.3,0]} castShadow receiveShadow><boxGeometry args={[w,d.h,dep]}/><meshStandardMaterial color={d.color} roughness={0.55} metalness={0.18} emissive={hovered||selected?d.accent:'#000000'} emissiveIntensity={hovered||selected?0.16:0}/></mesh>
  <Windows w={w} h={d.h} d={dep} night={night} accent={d.accent}/>
  <mesh position={[0,d.h+0.45,0]} castShadow><boxGeometry args={[w+0.35,0.3,dep+0.35]}/><meshStandardMaterial color="#141e29" roughness={0.7}/></mesh>
  {d.id==='civic'&&<><mesh position={[0,d.h+1.7,0]}><cylinderGeometry args={[0.07,0.16,2.6,8]}/><meshStandardMaterial color="#c8d6e2" metalness={0.7} roughness={0.3}/></mesh><mesh position={[0,d.h-0.8,dep/2+0.06]}><planeGeometry args={[2.4,1.1]}/><meshStandardMaterial color="#0d2b3a" emissive={d.accent} emissiveIntensity={night?0.85:0.35}/></mesh></>}
  {d.id==='arohi'&&<><mesh position={[0,d.h+0.9,0]} castShadow><sphereGeometry args={[1.55,28,16,0,Math.PI*2,0,Math.PI/2]}/><meshStandardMaterial color="#33507e" roughness={0.25} metalness={0.35} transparent opacity={0.92}/></mesh>{[2.1,2.7,3.3].map((r,i)=><mesh key={r} position={[0,d.h+0.65+i*0.28,0]} rotation={[Math.PI/2,0,0]}><torusGeometry args={[r,0.035,8,64]}/><meshStandardMaterial color={d.accent} emissive={d.accent} emissiveIntensity={night?0.9:0.3}/></mesh>)}</>}
  {d.id==='medi'&&<><group position={[0,d.h+1.05,0]}><mesh><boxGeometry args={[1.5,0.42,0.42]}/><meshStandardMaterial color="#e8f6f2" emissive="#2fae8f" emissiveIntensity={night?0.7:0.15}/></mesh><mesh><boxGeometry args={[0.42,1.5,0.42]}/><meshStandardMaterial color="#e8f6f2" emissive="#2fae8f" emissiveIntensity={night?0.7:0.15}/></mesh></group><mesh position={[3.4,0.42,0]}><cylinderGeometry args={[1.25,1.25,0.16,28]}/><meshStandardMaterial color="#22303d" roughness={0.8}/></mesh></>}
  {d.id==='anim'&&<>{[-1.2,0,1.2].map((x,i)=><mesh key={x} position={[x,d.h+1.0,0.4]} rotation={[-0.35,(i-1)*0.35,0]} castShadow><boxGeometry args={[1.05,1.5,0.08]}/><meshStandardMaterial color={i===1?'#3a2a4d':'#2c2138'} emissive={d.accent} emissiveIntensity={night?0.55:0.18}/></mesh>)}</>}
  {d.id==='hotel'&&<><mesh position={[0,1.0,dep/2+0.85]} castShadow><boxGeometry args={[3.4,0.16,1.7]}/><meshStandardMaterial color="#7a4b28" roughness={0.6}/></mesh>{[2.4,3.8,5.2].map(y=><mesh key={y} position={[0,y,dep/2+0.28]}><boxGeometry args={[w-0.4,0.12,0.55]}/><meshStandardMaterial color="#8a5a33" roughness={0.65}/></mesh>)}</>}
  {(selected||hovered)&&<mesh position={[0,0.08,0]} rotation={[-Math.PI/2,0,0]}><ringGeometry args={[Math.max(w,dep)*0.78,Math.max(w,dep)*0.86,48]}/><meshBasicMaterial color={d.accent} transparent opacity={0.9}/></mesh>}
 </group>;}

function Ground({night}){const trees=useMemo(()=>{const a=[];let s=7;const rnd=()=>{s=(s*16807)%2147483647;return s/2147483647;};for(let i=0;i<70;i++){const x=-16+rnd()*32,z=-14+rnd()*28;if(Math.abs(x)<2.4||Math.abs(z)<2.2)continue;a.push([x,z,0.7+rnd()*0.7]);}return a;},[]);
return <group>
 <mesh rotation={[-Math.PI/2,0,0]} receiveShadow><planeGeometry args={[42,34]}/><meshStandardMaterial color={night?'#101a24':'#26343a'} roughness={1}/></mesh>
 {[[0,0,4.4,34],[0,0,42,4.2]].map((r,i)=><mesh key={i} position={[r[0],0.02,r[1]]} rotation={[-Math.PI/2,0,0]} receiveShadow><planeGeometry args={[r[2],r[3]]}/><meshStandardMaterial color={night?'#0b1119':'#1a232e'} roughness={0.95}/></mesh>)}
 {Array.from({length:15},(_,i)=>-14+i*2).map(x=><mesh key={'x'+x} position={[x,0.035,0]} rotation={[-Math.PI/2,0,0]}><planeGeometry args={[1.1,0.16]}/><meshBasicMaterial color="#d8c98a"/></mesh>)}
 {Array.from({length:13},(_,i)=>-12+i*2).map(z=><mesh key={'z'+z} position={[0,0.035,z]} rotation={[-Math.PI/2,0,0]}><planeGeometry args={[0.16,1.1]}/><meshBasicMaterial color="#d8c98a"/></mesh>)}
 {trees.map((t,i)=><group key={i} position={[t[0],0,t[1]]} scale={t[2]}><mesh position={[0,0.35,0]}><cylinderGeometry args={[0.07,0.1,0.7,6]}/><meshStandardMaterial color="#4a3826"/></mesh><mesh position={[0,1.05,0]} castShadow><coneGeometry args={[0.55,1.35,8]}/><meshStandardMaterial color={night?'#17382c':'#245c40'} roughness={0.9}/></mesh></group>)}
 {[-12,-6,6,12].map(x=>[-3.2,3.2].map(z=><group key={x+':'+z} position={[x,0,z]}><mesh position={[0,1.1,0]}><cylinderGeometry args={[0.05,0.05,2.2,6]}/><meshStandardMaterial color="#39485a" metalness={0.6}/></mesh><mesh position={[0,2.25,0]}><sphereGeometry args={[0.16,12,10]}/><meshStandardMaterial color="#ffe2a8" emissive="#ffb84d" emissiveIntensity={night?2.2:0.25}/></mesh>{night&&<pointLight position={[0,2.3,0]} intensity={5} distance={7} color="#ffc37a"/>}</group>))}
</group>;}

function CameraRig({target,controlsRef,resetKey}){useThree();const goal=useRef(null);
 useEffect(()=>{goal.current=target?new THREE.Vector3(target[0],3.2,target[2]):new THREE.Vector3(0,2.5,0);},[target,resetKey]);
 useFrame(()=>{if(!goal.current||!controlsRef.current)return;controlsRef.current.target.lerp(goal.current,0.045);controlsRef.current.update();});
 return null;}

export default function AICity(){
 const [night,setNight]=useState(true);const [selected,setSelected]=useState('civic');const [hovered,setHovered]=useState(null);
 const [tour,setTour]=useState(false);const [resetKey,setResetKey]=useState(0);const controlsRef=useRef();
 const reduced=typeof window!=='undefined'&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
 const sel=DISTRICTS.find(d=>d.id===selected);
 useEffect(()=>{if(!tour||reduced)return;let i=DISTRICTS.findIndex(d=>d.id===selected);const t=setInterval(()=>{i=(i+1)%DISTRICTS.length;setSelected(DISTRICTS[i].id);},4200);return ()=>clearInterval(t);},[tour,reduced]);
 const reset=useCallback(()=>{setSelected(null);setTour(false);setResetKey(k=>k+1);},[]);
 return <div className="city" data-testid="ai-city">
  <header className="city__bar"><div><p className="city__kicker">Interactive AI City</p><h1>Shyam Mohan Vishwakarma — project districts</h1></div>
   <nav aria-label="City controls">
    <button type="button" onClick={()=>setNight(n=>!n)}>{night?'Day mode':'Night mode'}</button>
    <button type="button" onClick={()=>setTour(t=>!t)} aria-pressed={tour}>{tour?'Stop tour':'Guided tour'}</button>
    <button type="button" onClick={reset}>Reset camera</button>
    <a href="?view=professional">Professional portfolio</a><a href="?view=lite">Lite version</a><a href="./">Cinematic portfolio</a>
   </nav></header>
  <div className="city__stage">
   <Canvas shadows dpr={[1,1.75]} camera={{position:[17,15,21],fov:42,near:0.1,far:120}} gl={{antialias:true}} onPointerMissed={()=>setSelected(null)}>
    <color attach="background" args={[night?'#0a1220':'#b9cdd6']}/><fog attach="fog" args={[night?'#0a1220':'#b9cdd6',34,78]}/>
    <hemisphereLight args={[night?'#8fb7ff':'#ffffff',night?'#16202e':'#5a6a5f',night?0.55:0.95]}/>
    <directionalLight position={[14,22,10]} intensity={night?0.85:2.1} color={night?'#bcd6ff':'#fff2dd'} castShadow shadow-mapSize={[1024,1024]}/>
    <Ground night={night}/>
    {DISTRICTS.map(d=><Building key={d.id} d={d} night={night} selected={selected===d.id} hovered={hovered===d.id} onSelect={setSelected} onHover={setHovered}/>)}
    <OrbitControls ref={controlsRef} enableDamping={!reduced} dampingFactor={0.08} minDistance={9} maxDistance={46} maxPolarAngle={Math.PI/2.15} enablePan enableZoom enableRotate touches={{ONE:THREE.TOUCH.ROTATE,TWO:THREE.TOUCH.DOLLY_PAN}}/>
    <CameraRig target={sel?sel.pos:null} controlsRef={controlsRef} resetKey={resetKey}/>
   </Canvas>
   <div className="city__hint" role="note">Drag to orbit · Scroll/pinch to zoom · Right-drag to pan · Click a building{hovered?` · ${DISTRICTS.find(d=>d.id===hovered).name}`:''}</div>
   <svg className="city__minimap" viewBox="0 0 100 80" role="group" aria-label="City minimap">
     <rect width="100" height="80" rx="6" fill={night?'#0e1724':'#d7e4ea'}/><path d="M50 0V80M0 40H100" stroke="#5b7186" strokeWidth="5"/>
     {DISTRICTS.map(d=><g key={d.id} onClick={()=>setSelected(d.id)} style={{cursor:'pointer'}}><circle cx={50+d.pos[0]*2.2} cy={40+d.pos[2]*2.2} r={selected===d.id?5:3.6} fill={d.accent} stroke="#0a1220" strokeWidth="1.4"><title>{d.name}</title></circle></g>)}
   </svg>
  </div>
  <div className="city__lower">
   <div className="city__list" role="listbox" aria-label="Project districts (keyboard accessible)">
    {DISTRICTS.map(d=><button key={d.id} type="button" role="option" aria-selected={selected===d.id} className={selected===d.id?'is-active':''} onClick={()=>setSelected(d.id)}>{d.name}<span>{d.status}</span></button>)}
   </div>
   {sel?<article className="city__panel" aria-live="polite"><p className="city__kicker">{sel.status}</p><h2>{sel.name} — {sel.project}</h2>
    <p><strong>Problem.</strong> {sel.problem}</p><p><strong>Solution.</strong> {sel.solution}</p>
    <p><strong>Architecture.</strong> {sel.architecture}</p><p><strong>Stack.</strong> {sel.stack}</p>
    <p><strong>Verified results.</strong> {sel.results}</p>
    {sel.link&&<p><a href={sel.link} target="_blank" rel="noopener noreferrer">Public repository ↗</a></p>}
   </article>:<article className="city__panel"><h2>Select a district</h2><p>Choose a building in the city, on the minimap, or from the keyboard-accessible list.</p></article>}
  </div>
 </div>;
}
