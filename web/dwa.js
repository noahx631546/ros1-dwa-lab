// SI units. Differential drive, circular footprint.
const dt=.1,R=.25,A=.8,B=2,V=1.2,W=1.6,goal=[11,4];
const maps=[
 ['空旷基准',[]],
 ['交错障碍',[[3.5,3.8,.65],[6,4.6,.7],[8.6,3.6,.6]]],
 ['狭窄通道',[[4,5.15,.65],[4,2.85,.65],[6,5.2,.65],[6,2.9,.65],[8,5.1,.65],[8,2.8,.65]]]
];
const distance=p=>Math.hypot(goal[0]-p.x,goal[1]-p.y);
function advance(p,v,w){
 const h=p.h+w*dt/2,s=w?2*v*Math.sin(w*dt/2)/w:v*dt;
 return {x:p.x+s*Math.cos(h),y:p.y+s*Math.sin(h),h:p.h+w*dt,v,w}
}
function gap(p,obs){
 let d=Math.min(p.x,12-p.x,p.y,8-p.y);
 for(const [x,y,r] of obs)d=Math.min(d,Math.sqrt((x-p.x)**2+(y-p.y)**2)-r)
 return d-R
}
function samples(a,b,n){
 const out=Array.from({length:n+1},(_,i)=>a+(b-a)*i/n);
 if(a<0&&b>0)out.push(0)
 return out
}
function plan(p,obs,k,T){
 const vs=samples(Math.max(0,p.v-A*dt),Math.min(V,p.v+A*dt),6);
 const ws=samples(Math.max(-W,p.w-B*dt),Math.min(W,p.w+B*dt),14);
 let best=null,paths=[];
 for(const v of vs)for(const w of ws){
  let q=p,d=gap(p,obs),path=[p],near=distance(p),hit=false;
  for(let i=0;i<Math.round(T/dt);i++){
   q=advance(q,v,w);path.push(q);
   d=Math.min(d,gap(q,obs));near=Math.min(near,distance(q));
   if(d<.06+v*dt/2){hit=true;break}
  }
  // Check a braking manoeuvre starting after one control period.
  let b=path[1];
  while(!hit&&b.v>0){
   b=advance(b,Math.max(0,b.v-A*dt),Math.sign(b.w)*Math.max(0,Math.abs(b.w)-B*dt));
   if(gap(b,obs)<.06+b.v*dt/2)hit=true
  }
  if(hit)continue;
  const err=Math.atan2(4-q.y,11-q.x)-q.h;
  const cost=(near<.24?near:distance(q)+.42*(1-Math.cos(err)))+k/(.2+Math.min(d,2))-.22*v+.05*Math.abs(w);
  const c={path,cost};paths.push(c);
  if(!best||cost<best.cost)best=c
 }
 return {best,paths,vs,ws}
}
function create(id=1,k=.32,T=2){
 const obs=maps[id][1],p={x:1,y:4,h:0,v:0,w:0};
 return {id,k,T,obs,p,history:[{...p,t:0,d:gap(p,obs),s:0}],min:gap(p,obs),s:0,status:'运行中',...plan(p,obs,k,T)}
}
function step(a){
 if(a.status!='运行中')return;
 if(!a.best){a.status='无可行轨迹';return}
 const p=a.p=a.best.path[1],d=gap(p,a.obs);
 a.min=Math.min(d,a.min);a.s+=p.v*dt;
 a.history.push({...p,t:a.history.length*dt,d,s:a.s});
 if(d<=0)a.status='碰撞';
 else if(distance(p)<=.25)a.status='到达';
 else if(a.history.length>600)a.status='超时';
 else Object.assign(a,plan(p,a.obs,a.k,a.T))
}
function csv(a){
 return 'time_s,x_m,y_m,yaw_rad,v_m_s,w_rad_s,gap_m,length_m\n'+a.history.map(p=>[p.t,p.x,p.y,p.h,p.v,p.w,p.d,p.s].map(v=>v.toFixed(5)).join(',')).join('\n')
}
if(typeof module!='undefined')module.exports={maps,create,step,csv,distance}
