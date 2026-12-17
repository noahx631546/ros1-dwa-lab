const {maps,create,step,csv,distance}=require('./dwa'),fs=require('fs'),assert=require('assert');
fs.mkdirSync('results',{recursive:true});
let table='地图,k,T_s,结果,耗时_s,路程_m,最小净距_m,终点误差_m\n';
for(let i=0;i<3;i++)for(let k of [0,.32,.70]){
 const a=create(i,k,2);
 while(a.status==='运行中')step(a);
 for(let [j,p] of a.history.entries()){
  assert(p.d>=.06);
  if(j){
   const q=a.history[j-1];
   assert(Math.abs(q.v-p.v)<=.080001&&Math.abs(q.w-p.w)<=.200001);
  }
 }
 assert(a.status==='到达'||(i===1&&k===.7&&a.status==='超时'));
 fs.writeFileSync('results/map'+i+'_k'+k+'.csv',csv(a));
 table+=[maps[i][0],k,2,a.status,...[a.history.at(-1).t,a.s,a.min,distance(a.p)].map(n=>n.toFixed(4))].join(',')+'\n'
}
fs.writeFileSync('results/汇总.csv','\ufeff'+table);console.log(table)
