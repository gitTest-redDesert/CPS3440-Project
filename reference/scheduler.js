(function(root){'use strict';
function mergeSort(input,cmp){
 const n=input.length;if(n<2)return input.slice();
 const mid=n>>1,a=mergeSort(input.slice(0,mid),cmp),b=mergeSort(input.slice(mid),cmp),out=[];let i=0,j=0;
 while(i<a.length&&j<b.length)out.push(cmp(a[i],b[j])<=0?a[i++]:b[j++]);
 return out.concat(a.slice(i),b.slice(j));
}
class Heap{
 constructor(cmp){this.a=[];this.cmp=cmp;}
 get length(){return this.a.length;} peek(){return this.a[0];}
 push(x){const a=this.a;a.push(x);let i=a.length-1;while(i){let p=(i-1)>>1;if(this.cmp(a[p],a[i])<=0)break;[a[p],a[i]]=[a[i],a[p]];i=p;}}
 pop(){const a=this.a,v=a[0],last=a.pop();if(a.length){a[0]=last;let i=0;while(true){let l=2*i+1,r=l+1,k=i;if(l<a.length&&this.cmp(a[l],a[k])<0)k=l;if(r<a.length&&this.cmp(a[r],a[k])<0)k=r;if(k===i)break;[a[k],a[i]]=[a[i],a[k]];i=k;}}return v;}
}
const arrival=(a,b)=>a.ready-b.ready||a.id-b.id;
function schedule(input,policy='FCFS',capacity=4){
 if(!['FCFS','SJF','Priority'].includes(policy))throw Error('Unknown policy');
 if(!Number.isInteger(capacity)||capacity<1||capacity>32)throw Error('Capacity must be 1–32');
 const ids=new Set();
 for(const j of input){if(!Number.isFinite(j.ready)||!Number.isFinite(j.service)||j.service<=0||!Number.isFinite(j.priority)||j.priority<0||!Number.isInteger(j.id)||ids.has(j.id))throw Error('Invalid or duplicate flight');ids.add(j.id);}
 if(!input.length)return [];
 const jobs=mergeSort(input,arrival),queue=[],out=[],free=new Heap((a,b)=>a-b),busy=new Heap((a,b)=>a.finish-b.finish||a.slot-b.slot);
 const ready=new Heap((a,b)=>(policy==='SJF'?a.service-b.service:b.priority-a.priority)||arrival(a,b));
 for(let c=0;c<capacity;c++)free.push(c);
 let i=0,head=0,time=jobs[0].ready;
 const waiting=()=>policy==='FCFS'?queue.length-head:ready.length;
 while(out.length<jobs.length){
  while(busy.length&&busy.peek().finish<=time)free.push(busy.pop().slot);
  while(i<jobs.length&&jobs[i].ready<=time){if(policy==='FCFS')queue.push(jobs[i++]);else ready.push(jobs[i++]);}
  while(free.length&&waiting()){
   const job=policy==='FCFS'?queue[head++]:ready.pop(),slot=free.pop(),finish=time+job.service;
   out.push({...job,slot,start:time,finish,wait:time-job.ready,turnaround:finish-job.ready});busy.push({finish,slot});
  }
  if(out.length===jobs.length)break;
  time=Math.min(i<jobs.length?jobs[i].ready:Infinity,busy.length?busy.peek().finish:Infinity);
 }
 return out;
}
function groups(input){const m=new Map();for(const j of input){const key=j.date+'|'+j.origin;if(!m.has(key))m.set(key,[]);m.get(key).push(j);}return m;}
function batch(input,policy='FCFS',capacity=4){const out=[];for(const rows of groups(input).values())out.push(...schedule(rows,policy,capacity));return out;}
function metrics(rows){
 if(!rows.length)return {count:0,meanWait:0,meanTurnaround:0,p95Wait:0,maxWait:0,slowdown:0,throughput:0};
 let sum=0,turn=0,slow=0,min=Infinity,max=-Infinity;
 for(const r of rows){sum+=r.wait;turn+=r.turnaround;slow+=r.turnaround/r.service;min=Math.min(min,r.ready);max=Math.max(max,r.finish);}
 const waits=mergeSort(rows.map(r=>r.wait),(a,b)=>a-b);
 return {count:rows.length,meanWait:sum/rows.length,meanTurnaround:turn/rows.length,p95Wait:waits[Math.ceil(rows.length*.95)-1],maxWait:waits.at(-1),slowdown:slow/rows.length,throughput:rows.length/(max-min)*60};
}
const api={mergeSort,Heap,schedule,batch,metrics,groups};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.AirlineScheduler=api;
})(typeof globalThis!=='undefined'?globalThis:this);
