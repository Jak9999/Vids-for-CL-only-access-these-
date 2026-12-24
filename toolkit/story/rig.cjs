const {createCanvas,GlobalFonts}=require('@napi-rs/canvas');GlobalFonts.registerFromPath('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf','PopB');
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,u)=>a+(b-a)*u,io=u=>{u=cl(u);return u*u*(3-2*u)},eo=u=>1-(1-cl(u))**3,pr=(t,a,d)=>cl((t-a)/d);
const blob=(c,p,col)=>{const n=p.length;c.beginPath();c.moveTo(p[0][0],p[0][1]);for(let i=0;i<n;i++){const a=p[(i+n-1)%n],b=p[i],d=p[(i+1)%n],e=p[(i+2)%n];c.bezierCurveTo(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,d[0],d[1])}c.closePath();if(col){c.fillStyle=col;c.fill()}};
const ell=(c,x,y,a,b,col,r=0)=>{c.beginPath();c.ellipse(x,y,Math.max(0,a),Math.max(0,b),r,0,Math.PI*2);c.fillStyle=col;c.fill()};
const rr=(c,x,y,w,h,r,col)=>{c.beginPath();c.roundRect(x,y,w,h,Math.min(r,Math.abs(w)/2,Math.abs(h)/2));if(col){c.fillStyle=col;c.fill()}};
module.exports={createCanvas,cl,lerp,io,eo,pr,blob,ell,rr};
