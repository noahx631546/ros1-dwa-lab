const fs=require('fs'),{maps}=require('./dwa');
let svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 580" width="960" height="580"><rect width="960" height="580" fill="#f3f7fb"/><g font-family="Microsoft YaHei,sans-serif" fill="#16354d"><text x="50" y="50" font-size="25" font-weight="bold">交错障碍 · 避障权重对路径的影响</text>';
const X=x=>60+x*70,Y=y=>610-y*70;
for(let x=0;x<=12;x++)svg+='<path stroke="#d7e2ed" d="M'+X(x)+' 120v420"/><text x="'+X(x)+'" y="563" text-anchor="middle">'+x+'</text>';
for(let y=1;y<=7;y++)svg+='<path stroke="#d7e2ed" d="M60 '+Y(y)+'h840"/><text x="32" y="'+(Y(y)+6)+'">'+y+'</text>';
for(let [x,y,r] of maps[1][1])svg+='<circle fill="#344e64" cx="'+X(x)+'" cy="'+Y(y)+'" r="'+r*70+'"/>';
for(let [i,k,color] of [[0,0,'#1671cb'],[1,.32,'#059681'],[2,.7,'#de7125']]){
 const points=fs.readFileSync('results/map1_k'+k+'.csv','utf8').split('\n').slice(1).map(s=>{let [,x,y]=s.split(',');return X(x)+','+Y(y)});
 svg+='<text x="'+(60+i*280)+'" y="93" font-weight="bold" fill="'+color+'">k = '+k+'　'+['11.4 s 到达','12.8 s 到达','60 s 超时'][i]+'</text><polyline stroke="'+color+'" fill="none" stroke-width="4" '+(i===1?'stroke-dasharray="7 6"':'')+' points="'+points.join(' ')+'"/><circle fill="'+color+'" r="5" cx="'+points.at(-1).split(',')[0]+'" cy="'+points.at(-1).split(',')[1]+'"/>'
}
fs.writeFileSync('results/轨迹.svg',svg+'<circle cx="770" cy="330" r="17.5" stroke="#059681" fill="none"/><text x="750" y="293">目标</text><text x="110" y="304">起点</text><text x="820" y="50">单位 m</text></g></svg>')
