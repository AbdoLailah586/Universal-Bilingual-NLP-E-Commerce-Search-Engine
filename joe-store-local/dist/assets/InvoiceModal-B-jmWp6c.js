import{a5 as ot,a as rt,j as m}from"./index-D08GXjZi.js";import{a as G,F as st,aW as V,X as at,m as it}from"./vendor-icons-ErQIB6Np.js";const R=function(n,c){let e=n;const a=K[c];let o=null,t=0,u=null;const w=[],b={},h=function(i,l){t=e*4+17,o=(function(s){const f=new Array(s);for(let d=0;d<s;d+=1){f[d]=new Array(s);for(let x=0;x<s;x+=1)f[d][x]=null}return f})(t),g(0,0),g(t-7,0),g(0,t-7),M(),B(),P(i,l),e>=7&&T(i),u==null&&(u=H(e,a,w)),L(u,l)},g=function(i,l){for(let s=-1;s<=7;s+=1)if(!(i+s<=-1||t<=i+s))for(let f=-1;f<=7;f+=1)l+f<=-1||t<=l+f||(0<=s&&s<=6&&(f==0||f==6)||0<=f&&f<=6&&(s==0||s==6)||2<=s&&s<=4&&2<=f&&f<=4?o[i+s][l+f]=!0:o[i+s][l+f]=!1)},k=function(){let i=0,l=0;for(let s=0;s<8;s+=1){h(!0,s);const f=O.getLostPoint(b);(s==0||i>f)&&(i=f,l=s)}return l},B=function(){for(let i=8;i<t-8;i+=1)o[i][6]==null&&(o[i][6]=i%2==0);for(let i=8;i<t-8;i+=1)o[6][i]==null&&(o[6][i]=i%2==0)},M=function(){const i=O.getPatternPosition(e);for(let l=0;l<i.length;l+=1)for(let s=0;s<i.length;s+=1){const f=i[l],d=i[s];if(o[f][d]==null)for(let x=-2;x<=2;x+=1)for(let y=-2;y<=2;y+=1)x==-2||x==2||y==-2||y==2||x==0&&y==0?o[f+x][d+y]=!0:o[f+x][d+y]=!1}},T=function(i){const l=O.getBCHTypeNumber(e);for(let s=0;s<18;s+=1){const f=!i&&(l>>s&1)==1;o[Math.floor(s/3)][s%3+t-8-3]=f}for(let s=0;s<18;s+=1){const f=!i&&(l>>s&1)==1;o[s%3+t-8-3][Math.floor(s/3)]=f}},P=function(i,l){const s=a<<3|l,f=O.getBCHTypeInfo(s);for(let d=0;d<15;d+=1){const x=!i&&(f>>d&1)==1;d<6?o[d][8]=x:d<8?o[d+1][8]=x:o[t-15+d][8]=x}for(let d=0;d<15;d+=1){const x=!i&&(f>>d&1)==1;d<8?o[8][t-d-1]=x:d<9?o[8][15-d-1+1]=x:o[8][15-d-1]=x}o[t-8][8]=!i},L=function(i,l){let s=-1,f=t-1,d=7,x=0;const y=O.getMaskFunction(l);for(let N=t-1;N>0;N-=2)for(N==6&&(N-=1);;){for(let A=0;A<2;A+=1)if(o[f][N-A]==null){let j=!1;x<i.length&&(j=(i[x]>>>d&1)==1),y(f,N-A)&&(j=!j),o[f][N-A]=j,d-=1,d==-1&&(x+=1,d=7)}if(f+=s,f<0||t<=f){f-=s,s=-s;break}}},F=function(i,l){let s=0,f=0,d=0;const x=new Array(l.length),y=new Array(l.length);for(let _=0;_<l.length;_+=1){const $=l[_].dataCount,E=l[_].totalCount-$;f=Math.max(f,$),d=Math.max(d,E),x[_]=new Array($);for(let S=0;S<x[_].length;S+=1)x[_][S]=255&i.getBuffer()[S+s];s+=$;const q=O.getErrorCorrectPolynomial(E),W=Q(x[_],q.getLength()-1).mod(q);y[_]=new Array(q.getLength()-1);for(let S=0;S<y[_].length;S+=1){const z=S+W.getLength()-y[_].length;y[_][S]=z>=0?W.getAt(z):0}}let N=0;for(let _=0;_<l.length;_+=1)N+=l[_].totalCount;const A=new Array(N);let j=0;for(let _=0;_<f;_+=1)for(let $=0;$<l.length;$+=1)_<x[$].length&&(A[j]=x[$][_],j+=1);for(let _=0;_<d;_+=1)for(let $=0;$<l.length;$+=1)_<y[$].length&&(A[j]=y[$][_],j+=1);return A},H=function(i,l,s){const f=Y.getRSBlocks(i,l),d=X();for(let y=0;y<s.length;y+=1){const N=s[y];d.put(N.getMode(),4),d.put(N.getLength(),O.getLengthInBits(N.getMode(),i)),N.write(d)}let x=0;for(let y=0;y<f.length;y+=1)x+=f[y].dataCount;if(d.getLengthInBits()>x*8)throw"code length overflow. ("+d.getLengthInBits()+">"+x*8+")";for(d.getLengthInBits()+4<=x*8&&d.put(0,4);d.getLengthInBits()%8!=0;)d.putBit(!1);for(;!(d.getLengthInBits()>=x*8||(d.put(236,8),d.getLengthInBits()>=x*8));)d.put(17,8);return F(d,f)};b.addData=function(i,l){l=l||"Byte";let s=null;switch(l){case"Numeric":s=lt(i);break;case"Alphanumeric":s=ct(i);break;case"Byte":s=dt(i);break;case"Kanji":s=ut(i);break;default:throw"mode:"+l}w.push(s),u=null},b.isDark=function(i,l){if(i<0||t<=i||l<0||t<=l)throw i+","+l;return o[i][l]},b.getModuleCount=function(){return t},b.make=function(){if(e<1){let i=1;for(;i<40;i++){const l=Y.getRSBlocks(i,a),s=X();for(let d=0;d<w.length;d++){const x=w[d];s.put(x.getMode(),4),s.put(x.getLength(),O.getLengthInBits(x.getMode(),i)),x.write(s)}let f=0;for(let d=0;d<l.length;d++)f+=l[d].dataCount;if(s.getLengthInBits()<=f*8)break}e=i}h(!1,k())},b.createTableTag=function(i,l){i=i||2,l=typeof l>"u"?i*4:l;let s="";s+='<table style="',s+=" border-width: 0px; border-style: none;",s+=" border-collapse: collapse;",s+=" padding: 0px; margin: "+l+"px;",s+='">',s+="<tbody>";for(let f=0;f<b.getModuleCount();f+=1){s+="<tr>";for(let d=0;d<b.getModuleCount();d+=1)s+='<td style="',s+=" border-width: 0px; border-style: none;",s+=" border-collapse: collapse;",s+=" padding: 0px; margin: 0px;",s+=" width: "+i+"px;",s+=" height: "+i+"px;",s+=" background-color: ",s+=b.isDark(f,d)?"#000000":"#ffffff",s+=";",s+='"/>';s+="</tr>"}return s+="</tbody>",s+="</table>",s},b.createSvgTag=function(i,l,s,f){let d={};typeof arguments[0]=="object"&&(d=arguments[0],i=d.cellSize,l=d.margin,s=d.alt,f=d.title),i=i||2,l=typeof l>"u"?i*4:l,s=typeof s=="string"?{text:s}:s||{},s.text=s.text||null,s.id=s.text?s.id||"qrcode-description":null,f=typeof f=="string"?{text:f}:f||{},f.text=f.text||null,f.id=f.text?f.id||"qrcode-title":null;const x=b.getModuleCount()*i+l*2;let y,N,A,j,_="",$;for($="l"+i+",0 0,"+i+" -"+i+",0 0,-"+i+"z ",_+='<svg version="1.1" xmlns="http://www.w3.org/2000/svg"',_+=d.scalable?"":' width="'+x+'px" height="'+x+'px"',_+=' viewBox="0 0 '+x+" "+x+'" ',_+=' preserveAspectRatio="xMinYMin meet"',_+=f.text||s.text?' role="img" aria-labelledby="'+D([f.id,s.id].join(" ").trim())+'"':"",_+=">",_+=f.text?'<title id="'+D(f.id)+'">'+D(f.text)+"</title>":"",_+=s.text?'<description id="'+D(s.id)+'">'+D(s.text)+"</description>":"",_+='<rect width="100%" height="100%" fill="white" cx="0" cy="0"/>',_+='<path d="',A=0;A<b.getModuleCount();A+=1)for(j=A*i+l,y=0;y<b.getModuleCount();y+=1)b.isDark(A,y)&&(N=y*i+l,_+="M"+N+","+j+$);return _+='" stroke="transparent" fill="black"/>',_+="</svg>",_},b.createDataURL=function(i,l){i=i||2,l=typeof l>"u"?i*4:l;const s=b.getModuleCount()*i+l*2,f=l,d=s-l;return mt(s,s,function(x,y){if(f<=x&&x<d&&f<=y&&y<d){const N=Math.floor((x-f)/i),A=Math.floor((y-f)/i);return b.isDark(A,N)?0:1}else return 1})},b.createImgTag=function(i,l,s){i=i||2,l=typeof l>"u"?i*4:l;const f=b.getModuleCount()*i+l*2;let d="";return d+="<img",d+=' src="',d+=b.createDataURL(i,l),d+='"',d+=' width="',d+=f,d+='"',d+=' height="',d+=f,d+='"',s&&(d+=' alt="',d+=D(s),d+='"'),d+="/>",d};const D=function(i){let l="";for(let s=0;s<i.length;s+=1){const f=i.charAt(s);switch(f){case"<":l+="&lt;";break;case">":l+="&gt;";break;case"&":l+="&amp;";break;case'"':l+="&quot;";break;default:l+=f;break}}return l},J=function(i){i=typeof i>"u"?2:i;const s=b.getModuleCount()*1+i*2,f=i,d=s-i;let x,y,N,A,j;const _={"██":"█","█ ":"▀"," █":"▄","  ":" "},$={"██":"▀","█ ":"▀"," █":" ","  ":" "};let E="";for(x=0;x<s;x+=2){for(N=Math.floor((x-f)/1),A=Math.floor((x+1-f)/1),y=0;y<s;y+=1)j="█",f<=y&&y<d&&f<=x&&x<d&&b.isDark(N,Math.floor((y-f)/1))&&(j=" "),f<=y&&y<d&&f<=x+1&&x+1<d&&b.isDark(A,Math.floor((y-f)/1))?j+=" ":j+="█",E+=i<1&&x+1>=d?$[j]:_[j];E+=`
`}return s%2&&i>0?E.substring(0,E.length-s-1)+Array(s+1).join("▀"):E.substring(0,E.length-1)};return b.createASCII=function(i,l){if(i=i||1,i<2)return J(l);i-=1,l=typeof l>"u"?i*2:l;const s=b.getModuleCount()*i+l*2,f=l,d=s-l;let x,y,N,A;const j=Array(i+1).join("██"),_=Array(i+1).join("  ");let $="",E="";for(x=0;x<s;x+=1){for(N=Math.floor((x-f)/i),E="",y=0;y<s;y+=1)A=1,f<=y&&y<d&&f<=x&&x<d&&b.isDark(N,Math.floor((y-f)/i))&&(A=0),E+=A?j:_;for(N=0;N<i;N+=1)$+=E+`
`}return $.substring(0,$.length-1)},b.renderTo2dContext=function(i,l){l=l||2;const s=b.getModuleCount();for(let f=0;f<s;f++)for(let d=0;d<s;d++)i.fillStyle=b.isDark(f,d)?"black":"white",i.fillRect(d*l,f*l,l,l)},b};R.stringToBytes=function(n){const c=[];for(let p=0;p<n.length;p+=1){const r=n.charCodeAt(p);c.push(r&255)}return c};R.createStringToBytes=function(n,c){const p=(function(){const e=pt(n),a=function(){const u=e.read();if(u==-1)throw"eof";return u};let o=0;const t={};for(;;){const u=e.read();if(u==-1)break;const w=a(),b=a(),h=a(),g=String.fromCharCode(u<<8|w),k=b<<8|h;t[g]=k,o+=1}if(o!=c)throw o+" != "+c;return t})(),r=63;return function(e){const a=[];for(let o=0;o<e.length;o+=1){const t=e.charCodeAt(o);if(t<128)a.push(t);else{const u=p[e.charAt(o)];typeof u=="number"?(u&255)==u?a.push(u):(a.push(u>>>8),a.push(u&255)):a.push(r)}}return a}};const C={MODE_NUMBER:1,MODE_ALPHA_NUM:2,MODE_8BIT_BYTE:4,MODE_KANJI:8},K={L:1,M:0,Q:3,H:2},I={PATTERN000:0,PATTERN001:1,PATTERN010:2,PATTERN011:3,PATTERN100:4,PATTERN101:5,PATTERN110:6,PATTERN111:7},O=(function(){const n=[[],[6,18],[6,22],[6,26],[6,30],[6,34],[6,22,38],[6,24,42],[6,26,46],[6,28,50],[6,30,54],[6,32,58],[6,34,62],[6,26,46,66],[6,26,48,70],[6,26,50,74],[6,30,54,78],[6,30,56,82],[6,30,58,86],[6,34,62,90],[6,28,50,72,94],[6,26,50,74,98],[6,30,54,78,102],[6,28,54,80,106],[6,32,58,84,110],[6,30,58,86,114],[6,34,62,90,118],[6,26,50,74,98,122],[6,30,54,78,102,126],[6,26,52,78,104,130],[6,30,56,82,108,134],[6,34,60,86,112,138],[6,30,58,86,114,142],[6,34,62,90,118,146],[6,30,54,78,102,126,150],[6,24,50,76,102,128,154],[6,28,54,80,106,132,158],[6,32,58,84,110,136,162],[6,26,54,82,110,138,166],[6,30,58,86,114,142,170]],c=1335,p=7973,r=21522,e={},a=function(o){let t=0;for(;o!=0;)t+=1,o>>>=1;return t};return e.getBCHTypeInfo=function(o){let t=o<<10;for(;a(t)-a(c)>=0;)t^=c<<a(t)-a(c);return(o<<10|t)^r},e.getBCHTypeNumber=function(o){let t=o<<12;for(;a(t)-a(p)>=0;)t^=p<<a(t)-a(p);return o<<12|t},e.getPatternPosition=function(o){return n[o-1]},e.getMaskFunction=function(o){switch(o){case I.PATTERN000:return function(t,u){return(t+u)%2==0};case I.PATTERN001:return function(t,u){return t%2==0};case I.PATTERN010:return function(t,u){return u%3==0};case I.PATTERN011:return function(t,u){return(t+u)%3==0};case I.PATTERN100:return function(t,u){return(Math.floor(t/2)+Math.floor(u/3))%2==0};case I.PATTERN101:return function(t,u){return t*u%2+t*u%3==0};case I.PATTERN110:return function(t,u){return(t*u%2+t*u%3)%2==0};case I.PATTERN111:return function(t,u){return(t*u%3+(t+u)%2)%2==0};default:throw"bad maskPattern:"+o}},e.getErrorCorrectPolynomial=function(o){let t=Q([1],0);for(let u=0;u<o;u+=1)t=t.multiply(Q([1,U.gexp(u)],0));return t},e.getLengthInBits=function(o,t){if(1<=t&&t<10)switch(o){case C.MODE_NUMBER:return 10;case C.MODE_ALPHA_NUM:return 9;case C.MODE_8BIT_BYTE:return 8;case C.MODE_KANJI:return 8;default:throw"mode:"+o}else if(t<27)switch(o){case C.MODE_NUMBER:return 12;case C.MODE_ALPHA_NUM:return 11;case C.MODE_8BIT_BYTE:return 16;case C.MODE_KANJI:return 10;default:throw"mode:"+o}else if(t<41)switch(o){case C.MODE_NUMBER:return 14;case C.MODE_ALPHA_NUM:return 13;case C.MODE_8BIT_BYTE:return 16;case C.MODE_KANJI:return 12;default:throw"mode:"+o}else throw"type:"+t},e.getLostPoint=function(o){const t=o.getModuleCount();let u=0;for(let h=0;h<t;h+=1)for(let g=0;g<t;g+=1){let k=0;const B=o.isDark(h,g);for(let M=-1;M<=1;M+=1)if(!(h+M<0||t<=h+M))for(let T=-1;T<=1;T+=1)g+T<0||t<=g+T||M==0&&T==0||B==o.isDark(h+M,g+T)&&(k+=1);k>5&&(u+=3+k-5)}for(let h=0;h<t-1;h+=1)for(let g=0;g<t-1;g+=1){let k=0;o.isDark(h,g)&&(k+=1),o.isDark(h+1,g)&&(k+=1),o.isDark(h,g+1)&&(k+=1),o.isDark(h+1,g+1)&&(k+=1),(k==0||k==4)&&(u+=3)}for(let h=0;h<t;h+=1)for(let g=0;g<t-6;g+=1)o.isDark(h,g)&&!o.isDark(h,g+1)&&o.isDark(h,g+2)&&o.isDark(h,g+3)&&o.isDark(h,g+4)&&!o.isDark(h,g+5)&&o.isDark(h,g+6)&&(u+=40);for(let h=0;h<t;h+=1)for(let g=0;g<t-6;g+=1)o.isDark(g,h)&&!o.isDark(g+1,h)&&o.isDark(g+2,h)&&o.isDark(g+3,h)&&o.isDark(g+4,h)&&!o.isDark(g+5,h)&&o.isDark(g+6,h)&&(u+=40);let w=0;for(let h=0;h<t;h+=1)for(let g=0;g<t;g+=1)o.isDark(g,h)&&(w+=1);const b=Math.abs(100*w/t/t-50)/5;return u+=b*10,u},e})(),U=(function(){const n=new Array(256),c=new Array(256);for(let r=0;r<8;r+=1)n[r]=1<<r;for(let r=8;r<256;r+=1)n[r]=n[r-4]^n[r-5]^n[r-6]^n[r-8];for(let r=0;r<255;r+=1)c[n[r]]=r;const p={};return p.glog=function(r){if(r<1)throw"glog("+r+")";return c[r]},p.gexp=function(r){for(;r<0;)r+=255;for(;r>=256;)r-=255;return n[r]},p})(),Q=function(n,c){if(typeof n.length>"u")throw n.length+"/"+c;const p=(function(){let e=0;for(;e<n.length&&n[e]==0;)e+=1;const a=new Array(n.length-e+c);for(let o=0;o<n.length-e;o+=1)a[o]=n[o+e];return a})(),r={};return r.getAt=function(e){return p[e]},r.getLength=function(){return p.length},r.multiply=function(e){const a=new Array(r.getLength()+e.getLength()-1);for(let o=0;o<r.getLength();o+=1)for(let t=0;t<e.getLength();t+=1)a[o+t]^=U.gexp(U.glog(r.getAt(o))+U.glog(e.getAt(t)));return Q(a,0)},r.mod=function(e){if(r.getLength()-e.getLength()<0)return r;const a=U.glog(r.getAt(0))-U.glog(e.getAt(0)),o=new Array(r.getLength());for(let t=0;t<r.getLength();t+=1)o[t]=r.getAt(t);for(let t=0;t<e.getLength();t+=1)o[t]^=U.gexp(U.glog(e.getAt(t))+a);return Q(o,0).mod(e)},r},Y=(function(){const n=[[1,26,19],[1,26,16],[1,26,13],[1,26,9],[1,44,34],[1,44,28],[1,44,22],[1,44,16],[1,70,55],[1,70,44],[2,35,17],[2,35,13],[1,100,80],[2,50,32],[2,50,24],[4,25,9],[1,134,108],[2,67,43],[2,33,15,2,34,16],[2,33,11,2,34,12],[2,86,68],[4,43,27],[4,43,19],[4,43,15],[2,98,78],[4,49,31],[2,32,14,4,33,15],[4,39,13,1,40,14],[2,121,97],[2,60,38,2,61,39],[4,40,18,2,41,19],[4,40,14,2,41,15],[2,146,116],[3,58,36,2,59,37],[4,36,16,4,37,17],[4,36,12,4,37,13],[2,86,68,2,87,69],[4,69,43,1,70,44],[6,43,19,2,44,20],[6,43,15,2,44,16],[4,101,81],[1,80,50,4,81,51],[4,50,22,4,51,23],[3,36,12,8,37,13],[2,116,92,2,117,93],[6,58,36,2,59,37],[4,46,20,6,47,21],[7,42,14,4,43,15],[4,133,107],[8,59,37,1,60,38],[8,44,20,4,45,21],[12,33,11,4,34,12],[3,145,115,1,146,116],[4,64,40,5,65,41],[11,36,16,5,37,17],[11,36,12,5,37,13],[5,109,87,1,110,88],[5,65,41,5,66,42],[5,54,24,7,55,25],[11,36,12,7,37,13],[5,122,98,1,123,99],[7,73,45,3,74,46],[15,43,19,2,44,20],[3,45,15,13,46,16],[1,135,107,5,136,108],[10,74,46,1,75,47],[1,50,22,15,51,23],[2,42,14,17,43,15],[5,150,120,1,151,121],[9,69,43,4,70,44],[17,50,22,1,51,23],[2,42,14,19,43,15],[3,141,113,4,142,114],[3,70,44,11,71,45],[17,47,21,4,48,22],[9,39,13,16,40,14],[3,135,107,5,136,108],[3,67,41,13,68,42],[15,54,24,5,55,25],[15,43,15,10,44,16],[4,144,116,4,145,117],[17,68,42],[17,50,22,6,51,23],[19,46,16,6,47,17],[2,139,111,7,140,112],[17,74,46],[7,54,24,16,55,25],[34,37,13],[4,151,121,5,152,122],[4,75,47,14,76,48],[11,54,24,14,55,25],[16,45,15,14,46,16],[6,147,117,4,148,118],[6,73,45,14,74,46],[11,54,24,16,55,25],[30,46,16,2,47,17],[8,132,106,4,133,107],[8,75,47,13,76,48],[7,54,24,22,55,25],[22,45,15,13,46,16],[10,142,114,2,143,115],[19,74,46,4,75,47],[28,50,22,6,51,23],[33,46,16,4,47,17],[8,152,122,4,153,123],[22,73,45,3,74,46],[8,53,23,26,54,24],[12,45,15,28,46,16],[3,147,117,10,148,118],[3,73,45,23,74,46],[4,54,24,31,55,25],[11,45,15,31,46,16],[7,146,116,7,147,117],[21,73,45,7,74,46],[1,53,23,37,54,24],[19,45,15,26,46,16],[5,145,115,10,146,116],[19,75,47,10,76,48],[15,54,24,25,55,25],[23,45,15,25,46,16],[13,145,115,3,146,116],[2,74,46,29,75,47],[42,54,24,1,55,25],[23,45,15,28,46,16],[17,145,115],[10,74,46,23,75,47],[10,54,24,35,55,25],[19,45,15,35,46,16],[17,145,115,1,146,116],[14,74,46,21,75,47],[29,54,24,19,55,25],[11,45,15,46,46,16],[13,145,115,6,146,116],[14,74,46,23,75,47],[44,54,24,7,55,25],[59,46,16,1,47,17],[12,151,121,7,152,122],[12,75,47,26,76,48],[39,54,24,14,55,25],[22,45,15,41,46,16],[6,151,121,14,152,122],[6,75,47,34,76,48],[46,54,24,10,55,25],[2,45,15,64,46,16],[17,152,122,4,153,123],[29,74,46,14,75,47],[49,54,24,10,55,25],[24,45,15,46,46,16],[4,152,122,18,153,123],[13,74,46,32,75,47],[48,54,24,14,55,25],[42,45,15,32,46,16],[20,147,117,4,148,118],[40,75,47,7,76,48],[43,54,24,22,55,25],[10,45,15,67,46,16],[19,148,118,6,149,119],[18,75,47,31,76,48],[34,54,24,34,55,25],[20,45,15,61,46,16]],c=function(e,a){const o={};return o.totalCount=e,o.dataCount=a,o},p={},r=function(e,a){switch(a){case K.L:return n[(e-1)*4+0];case K.M:return n[(e-1)*4+1];case K.Q:return n[(e-1)*4+2];case K.H:return n[(e-1)*4+3];default:return}};return p.getRSBlocks=function(e,a){const o=r(e,a);if(typeof o>"u")throw"bad rs block @ typeNumber:"+e+"/errorCorrectionLevel:"+a;const t=o.length/3,u=[];for(let w=0;w<t;w+=1){const b=o[w*3+0],h=o[w*3+1],g=o[w*3+2];for(let k=0;k<b;k+=1)u.push(c(h,g))}return u},p})(),X=function(){const n=[];let c=0;const p={};return p.getBuffer=function(){return n},p.getAt=function(r){const e=Math.floor(r/8);return(n[e]>>>7-r%8&1)==1},p.put=function(r,e){for(let a=0;a<e;a+=1)p.putBit((r>>>e-a-1&1)==1)},p.getLengthInBits=function(){return c},p.putBit=function(r){const e=Math.floor(c/8);n.length<=e&&n.push(0),r&&(n[e]|=128>>>c%8),c+=1},p},lt=function(n){const c=C.MODE_NUMBER,p=n,r={};r.getMode=function(){return c},r.getLength=function(o){return p.length},r.write=function(o){const t=p;let u=0;for(;u+2<t.length;)o.put(e(t.substring(u,u+3)),10),u+=3;u<t.length&&(t.length-u==1?o.put(e(t.substring(u,u+1)),4):t.length-u==2&&o.put(e(t.substring(u,u+2)),7))};const e=function(o){let t=0;for(let u=0;u<o.length;u+=1)t=t*10+a(o.charAt(u));return t},a=function(o){if("0"<=o&&o<="9")return o.charCodeAt(0)-48;throw"illegal char :"+o};return r},ct=function(n){const c=C.MODE_ALPHA_NUM,p=n,r={};r.getMode=function(){return c},r.getLength=function(a){return p.length},r.write=function(a){const o=p;let t=0;for(;t+1<o.length;)a.put(e(o.charAt(t))*45+e(o.charAt(t+1)),11),t+=2;t<o.length&&a.put(e(o.charAt(t)),6)};const e=function(a){if("0"<=a&&a<="9")return a.charCodeAt(0)-48;if("A"<=a&&a<="Z")return a.charCodeAt(0)-65+10;switch(a){case" ":return 36;case"$":return 37;case"%":return 38;case"*":return 39;case"+":return 40;case"-":return 41;case".":return 42;case"/":return 43;case":":return 44;default:throw"illegal char :"+a}};return r},dt=function(n){const c=C.MODE_8BIT_BYTE,p=R.stringToBytes(n),r={};return r.getMode=function(){return c},r.getLength=function(e){return p.length},r.write=function(e){for(let a=0;a<p.length;a+=1)e.put(p[a],8)},r},ut=function(n){const c=C.MODE_KANJI,p=R.stringToBytes;(function(a,o){const t=p(a);if(t.length!=2||(t[0]<<8|t[1])!=o)throw"sjis not supported."})("友",38726);const r=p(n),e={};return e.getMode=function(){return c},e.getLength=function(a){return~~(r.length/2)},e.write=function(a){const o=r;let t=0;for(;t+1<o.length;){let u=(255&o[t])<<8|255&o[t+1];if(33088<=u&&u<=40956)u-=33088;else if(57408<=u&&u<=60351)u-=49472;else throw"illegal char at "+(t+1)+"/"+u;u=(u>>>8&255)*192+(u&255),a.put(u,13),t+=2}if(t<o.length)throw"illegal char at "+(t+1)},e},et=function(){const n=[],c={};return c.writeByte=function(p){n.push(p&255)},c.writeShort=function(p){c.writeByte(p),c.writeByte(p>>>8)},c.writeBytes=function(p,r,e){r=r||0,e=e||p.length;for(let a=0;a<e;a+=1)c.writeByte(p[a+r])},c.writeString=function(p){for(let r=0;r<p.length;r+=1)c.writeByte(p.charCodeAt(r))},c.toByteArray=function(){return n},c.toString=function(){let p="";p+="[";for(let r=0;r<n.length;r+=1)r>0&&(p+=","),p+=n[r];return p+="]",p},c},ft=function(){let n=0,c=0,p=0,r="";const e={},a=function(t){r+=String.fromCharCode(o(t&63))},o=function(t){if(t<0)throw"n:"+t;if(t<26)return 65+t;if(t<52)return 97+(t-26);if(t<62)return 48+(t-52);if(t==62)return 43;if(t==63)return 47;throw"n:"+t};return e.writeByte=function(t){for(n=n<<8|t&255,c+=8,p+=1;c>=6;)a(n>>>c-6),c-=6},e.flush=function(){if(c>0&&(a(n<<6-c),n=0,c=0),p%3!=0){const t=3-p%3;for(let u=0;u<t;u+=1)r+="="}},e.toString=function(){return r},e},pt=function(n){const c=n;let p=0,r=0,e=0;const a={};a.read=function(){for(;e<8;){if(p>=c.length){if(e==0)return-1;throw"unexpected end of file./"+e}const u=c.charAt(p);if(p+=1,u=="=")return e=0,-1;if(u.match(/^\s$/))continue;r=r<<6|o(u.charCodeAt(0)),e+=6}const t=r>>>e-8&255;return e-=8,t};const o=function(t){if(65<=t&&t<=90)return t-65;if(97<=t&&t<=122)return t-97+26;if(48<=t&&t<=57)return t-48+52;if(t==43)return 62;if(t==47)return 63;throw"c:"+t};return a},ht=function(n,c){const p=n,r=c,e=new Array(n*c),a={};a.setPixel=function(w,b,h){e[b*p+w]=h},a.write=function(w){w.writeString("GIF87a"),w.writeShort(p),w.writeShort(r),w.writeByte(128),w.writeByte(0),w.writeByte(0),w.writeByte(0),w.writeByte(0),w.writeByte(0),w.writeByte(255),w.writeByte(255),w.writeByte(255),w.writeString(","),w.writeShort(0),w.writeShort(0),w.writeShort(p),w.writeShort(r),w.writeByte(0);const b=2,h=t(b);w.writeByte(b);let g=0;for(;h.length-g>255;)w.writeByte(255),w.writeBytes(h,g,255),g+=255;w.writeByte(h.length-g),w.writeBytes(h,g,h.length-g),w.writeByte(0),w.writeString(";")};const o=function(w){const b=w;let h=0,g=0;const k={};return k.write=function(B,M){if(B>>>M)throw"length over";for(;h+M>=8;)b.writeByte(255&(B<<h|g)),M-=8-h,B>>>=8-h,g=0,h=0;g=B<<h|g,h=h+M},k.flush=function(){h>0&&b.writeByte(g)},k},t=function(w){const b=1<<w,h=(1<<w)+1;let g=w+1;const k=u();for(let L=0;L<b;L+=1)k.add(String.fromCharCode(L));k.add(String.fromCharCode(b)),k.add(String.fromCharCode(h));const B=et(),M=o(B);M.write(b,g);let T=0,P=String.fromCharCode(e[T]);for(T+=1;T<e.length;){const L=String.fromCharCode(e[T]);T+=1,k.contains(P+L)?P=P+L:(M.write(k.indexOf(P),g),k.size()<4095&&(k.size()==1<<g&&(g+=1),k.add(P+L)),P=L)}return M.write(k.indexOf(P),g),M.write(h,g),M.flush(),B.toByteArray()},u=function(){const w={};let b=0;const h={};return h.add=function(g){if(h.contains(g))throw"dup key:"+g;w[g]=b,b+=1},h.size=function(){return b},h.indexOf=function(g){return w[g]},h.contains=function(g){return typeof w[g]<"u"},h};return a},mt=function(n,c,p){const r=ht(n,c);for(let t=0;t<c;t+=1)for(let u=0;u<n;u+=1)r.setPixel(u,t,p(u,t));const e=et();r.write(e);const a=ft(),o=e.toByteArray();for(let t=0;t<o.length;t+=1)a.writeByte(o[t]);return a.flush(),"data:image/gif;base64,"+a};R.stringToBytes;function v(n){return String(n??"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&#39;")}function gt(n){try{const p=((R==null?void 0:R.default)||R)(0,"M");p.addData(n),p.make();const r=p.createSvgTag({cellSize:4,margin:1});return`data:image/svg+xml;utf8,${encodeURIComponent(r)}`}catch{return""}}function nt(n,c){const p=n.invoice_number||`INV-${n.order_number}`,r=n.created_at||new Date().toISOString(),e=new Date(r).toLocaleString("ar-EG",{year:"numeric",month:"short",day:"numeric",hour:"2-digit",minute:"2-digit"}),a=c.store_name_ar||"جو ستور - JOE STORE",o=c.store_address_ar||"المنصورة، الدقهلية، مصر",t=c.store_phone||"01554826209",u=String(c.commercial_register||"").trim()||"قيد التحديث",w=String(c.tax_id||"").trim()||"قيد التحديث",b=Number(c.vat_rate||0),h=Number.isFinite(b)&&b>0&&b<=25?b:0,g=Number(n.subtotal||0),k=Number(n.discount||0),B=Number(n.shipping_fee||0),M=Number(n.total||Math.max(0,g-k+B)),T=Math.max(0,g-k),P=h>0?Math.round(T*h/(100+h)):0,L=Math.max(0,T-P),F=n.payment_method==="cod"?"الدفع عند الاستلام (COD)":n.payment_method==="instapay"?"إنستاباي (InstaPay)":n.payment_method==="vodafone_cash"?"فودافون كاش":"بطاقة بنكية أونلاين",H=n.payment_scope==="deposit"&&Number(n.deposit_amount||0)>0,D=H?Number(n.deposit_amount||0):0,J=n.payment_status==="paid"||n.payment_status==="verified"?"مدفوعة / موثقة":n.payment_status==="deposit_paid"||H?`عربون ${D.toLocaleString("en-US")} ج.م (${n.payment_status==="deposit_paid"?"مدفوع":"قيد التأكيد"})`:"مستحقة عند الاستلام",i=[`STORE:${a}`,`INV:${p}`,`ORD:${n.order_number}`,`CR:${u}`,`TAX:${w}`,`TOTAL:${M.toFixed(2)} EGP`,`VAT:${P.toFixed(2)}`,`DATE:${r}`].join("|");return{invoiceNumber:p,orderNumber:n.order_number,issuedAt:e,issuedIso:r,sellerName:a,sellerAddress:o,sellerPhone:t,commercialRegister:u,taxId:w,buyerName:n.customer_name||"عميل جو ستور",buyerPhone:n.customer_phone||"",buyerAddress:ot(n)||[n.governorate,n.city].filter(Boolean).join(" - "),paymentMethodLabel:F,paymentStatusLabel:J,items:(n.items||[]).map(l=>{var x,y,N,A,j;const s=Number(((x=l.product)==null?void 0:x.price)||0),f=Math.max(1,Number(l.quantity||1)),d=[l.selected_storage||((y=l.product)==null?void 0:y.storage),l.selected_color||((N=l.product)==null?void 0:N.color_ar)].filter(Boolean).join(" • ");return{name:((A=l.product)==null?void 0:A.name_ar)||((j=l.product)==null?void 0:j.name_en)||"منتج",variant:d,quantity:f,unitPrice:s,lineTotal:s*f}}),subtotal:g,discount:k,couponCode:n.coupon_code,shippingFee:B,vatRate:h,vatAmount:P,preVatSubtotal:L,total:M,qrPayload:i,qrDataUri:gt(i)}}function xt(n){if(typeof window>"u")return!1;const c=window.open("","_blank","width=860,height=920");if(!c)return!1;try{c.opener=null}catch{}const p=n.items.map((e,a)=>`
      <tr>
        <td>${a+1}</td>
        <td><strong>${v(e.name)}</strong>${e.variant?`<div class="sub">${v(e.variant)}</div>`:""}</td>
        <td>${e.quantity}</td>
        <td>${e.unitPrice.toLocaleString("en-US")} ج.م</td>
        <td><strong>${e.lineTotal.toLocaleString("en-US")} ج.م</strong></td>
      </tr>`).join(""),r=`<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8" />
<title>فاتورة إلكترونية ${v(n.invoiceNumber)}</title>
<style>
  * { box-sizing: border-box; font-family: 'Cairo', 'Segoe UI', Tahoma, sans-serif; }
  body { margin: 0; padding: 24px; color: #0f172a; background: #fff; }
  .sheet { max-width: 780px; margin: 0 auto; border: 1px solid #cbd5e1; border-radius: 14px; padding: 24px; }
  .header { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; border-bottom: 2px solid #f59e0b; padding-bottom: 16px; }
  h1 { margin: 0 0 6px; font-size: 22px; }
  .meta { font-size: 12px; color: #475569; line-height: 1.7; }
  .qr { width: 112px; height: 112px; border: 1px solid #e2e8f0; border-radius: 10px; padding: 4px; background: #fff; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin: 16px 0; }
  .box { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; padding: 12px; font-size: 12px; line-height: 1.7; }
  table { width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 12px; }
  th, td { border-bottom: 1px solid #e2e8f0; padding: 9px 8px; text-align: right; }
  th { background: #f1f5f9; font-weight: 800; }
  .sub { font-size: 11px; color: #64748b; }
  .totals { width: 320px; margin-right: auto; font-size: 13px; }
  .totals div { display: flex; justify-content: space-between; padding: 5px 0; border-bottom: 1px dashed #e2e8f0; }
  .totals .grand { font-size: 16px; font-weight: 900; border-top: 2px solid #0f172a; border-bottom: none; padding-top: 8px; }
  .foot { margin-top: 18px; padding-top: 12px; border-top: 1px solid #e2e8f0; font-size: 11px; color: #64748b; display: flex; justify-content: space-between; }
  @media print { body { padding: 0; } .sheet { border: none; } }
</style>
</head>
<body>
  <div class="sheet">
    <div class="header">
      <div>
        <h1>فاتورة إلكترونية — ${v(n.sellerName)}</h1>
        <div class="meta">
          <div>رقم الفاتورة: <strong>${v(n.invoiceNumber)}</strong> | رقم الطلب: <strong>#${v(n.orderNumber)}</strong></div>
          <div>تاريخ الإصدار: ${v(n.issuedAt)}</div>
          <div>السجل التجاري: <strong>${v(n.commercialRegister)}</strong> | الرقم الضريبي: <strong>${v(n.taxId)}</strong></div>
          <div>العنوان: ${v(n.sellerAddress)} | هاتف: ${v(n.sellerPhone)}</div>
        </div>
      </div>
      ${n.qrDataUri?`<img class="qr" src="${v(n.qrDataUri)}" alt="QR الفاتورة" />`:""}
    </div>

    <div class="grid">
      <div class="box">
        <strong>بيانات العميل:</strong><br/>
        الاسم: ${v(n.buyerName)}<br/>
        الهاتف: ${v(n.buyerPhone)}<br/>
        العنوان: ${v(n.buyerAddress)}
      </div>
      <div class="box">
        <strong>بيانات الدفع:</strong><br/>
        الطريقة: ${v(n.paymentMethodLabel)}<br/>
        الحالة: ${v(n.paymentStatusLabel)}
      </div>
    </div>

    <table>
      <thead>
        <tr>
          <th>#</th>
          <th>المنتج والمواصفات</th>
          <th>الكمية</th>
          <th>سعر الوحدة</th>
          <th>الإجمالي</th>
        </tr>
      </thead>
      <tbody>${p}</tbody>
    </table>

    <div class="totals">
      <div><span>المجموع الفرعي:</span><span>${n.subtotal.toLocaleString("en-US")} ج.م</span></div>
      ${n.discount>0?`<div><span>الخصم ${n.couponCode?`(${v(n.couponCode)})`:""}:</span><span>-${n.discount.toLocaleString("en-US")} ج.م</span></div>`:""}
      ${n.vatRate>0?`<div><span>الصافي قبل الضريبة:</span><span>${n.preVatSubtotal.toLocaleString("en-US")} ج.م</span></div><div><span>ضريبة القيمة المضافة (${n.vatRate}%):</span><span>${n.vatAmount.toLocaleString("en-US")} ج.م</span></div>`:""}
      <div><span>رسوم الشحن:</span><span>${n.shippingFee===0?"مجاني":`${n.shippingFee.toLocaleString("en-US")} ج.م`}</span></div>
      <div class="grand"><span>الإجمالي النهائي:</span><span>${n.total.toLocaleString("en-US")} ج.م</span></div>
    </div>

    <div class="foot">
      <span>فاتورة إلكترونية صادرة آلياً عبر نظام JOE STORE</span>
      <span>صالحة للمراجعة والضمان عند تقديمها</span>
    </div>
  </div>
  <script>window.onload = function () { setTimeout(function () { window.print(); }, 180); };<\/script>
</body>
</html>`;return c.document.open(),c.document.write(r),c.document.close(),!0}const Z={label_100x150:{widthMm:100,heightMm:150,marginMm:3,labelAr:"بوليصة شحن حرارية قياسية (100 × 150 مم)",labelEn:"Thermal Waybill Label (100 × 150 mm)"},receipt_80:{widthMm:80,heightMm:210,marginMm:3,labelAr:"رول كاشير حراري 80 مم (80 × 210 مم)",labelEn:"Thermal Receipt Roll 80 mm"},receipt_58:{widthMm:58,heightMm:190,marginMm:2,labelAr:"رول كاشير صغير 58 مم (58 × 190 مم)",labelEn:"Compact Thermal Roll 58 mm"},a4:{widthMm:210,heightMm:297,marginMm:10,labelAr:"ورق A4 مكتبي (210 × 297 مم)",labelEn:"Office A4 Sheet (210 × 297 mm)"},custom:{widthMm:100,heightMm:150,marginMm:3,labelAr:"مقاس مخصص بالملليمتر (عرض × ارتفاع)",labelEn:"Custom Paper Size (mm)"}};function bt(n){const c=(n==null?void 0:n.print_settings)||{},p=c.paper_preset&&c.paper_preset in Z?c.paper_preset:"label_100x150",r=Z[p],e=(t,u,w,b)=>{const h=Number(t);return Number.isFinite(h)?Math.min(w,Math.max(u,h)):b},a=e(c.paper_width_mm,40,260,r.widthMm),o=e(c.paper_height_mm,40,420,r.heightMm);return{auto_print_enabled:!!c.auto_print_enabled,paper_preset:p,paper_width_mm:a,paper_height_mm:o,margin_mm:e(c.margin_mm,0,25,r.marginMm),font_scale:e(c.font_scale,.7,1.45,1),template_mode:c.template_mode==="waybill"||c.template_mode==="invoice"||c.template_mode==="combined"?c.template_mode:"combined",copies:Math.round(e(c.copies,1,5,1)),show_logo:c.show_logo!==!1,show_qr:c.show_qr!==!1,show_prices:c.show_prices!==!1,show_item_sku:c.show_item_sku!==!1,printer_name:String(c.printer_name||"").trim(),footer_note:String(c.footer_note||"").trim()||"تُراجع المنتجات وتُفحص بالضمان الرسمي من JOE STORE - للتواصل خدمة العملاء أعلاه"}}function tt(n,c,p){var i;const r=bt(c),e=nt(n,c),a=(p==null?void 0:p.logoSrc)||(typeof window<"u"&&((i=window.location)!=null&&i.origin)?`${window.location.origin}/logo.png`:"/logo.png"),o=/^(https?:\/\/|\/(?!\/))/i.test(String(a||"").trim())?String(a).trim():"/logo.png",t=r.paper_width_mm<=85,u=r.template_mode==="waybill",w=r.template_mode==="invoice",b=Math.max(36,r.paper_width_mm-r.margin_mm*2),h=(t?9.5:r.paper_width_mm<=120?10.5:12.5)*r.font_scale,g=n.payment_status==="paid"||n.payment_status==="verified",k=n.payment_scope==="deposit"&&Number(n.deposit_amount||0)>0,B=k?Number(n.deposit_amount||0):0,M=k?Math.max(0,Number(n.remaining_amount??e.total-B)):e.total,T=g?0:M,P=[n.governorate,n.city].filter(Boolean),L=[n.landmark?`علامة مميزة: ${n.landmark}`:"",n.delivery_instructions?`ملاحظات المندوب: ${n.delivery_instructions}`:"",n.notes?`ملاحظات الطلب: ${n.notes}`:""].filter(Boolean).join(" | "),F=String(n.customer_secondary_phone||"").trim(),H=(n.items||[]).map((l,s)=>{var A,j,_,$,E,q;const f=Number(((A=l.product)==null?void 0:A.price)||0),d=Math.max(1,Number(l.quantity||1)),x=f*d,y=[l.selected_storage||((j=l.product)==null?void 0:j.storage),l.selected_color||((_=l.product)==null?void 0:_.color_ar)].filter(Boolean).join(" • "),N=r.show_item_sku&&(($=l.product)!=null&&$.sku)?`SKU: ${l.product.sku}`:"";return`
      <tr>
        <td class="c-idx">${s+1}</td>
        <td class="c-name">
          <div class="p-title">${v(((E=l.product)==null?void 0:E.name_ar)||((q=l.product)==null?void 0:q.name_en)||"منتج")}</div>
          ${y||N?`<div class="p-sub">${v([y,N].filter(Boolean).join(" | "))}</div>`:""}
        </td>
        <td class="c-qty">×${d}</td>
        ${r.show_prices&&!u?`<td class="c-price">${x.toLocaleString("en-US")} ج.م</td>`:""}
      </tr>`}).join(""),D=`
  <div class="sheet">
    <header class="head">
      <div class="brand-wrap">
        ${r.show_logo?`<div class="logo-box"><img src="${v(o)}" alt="JOE STORE" /></div>`:""}
        <div>
          <div class="brand-title">JOE STORE</div>
          <div class="brand-sub">${v(e.sellerName)}</div>
          <div class="brand-contact">خدمة العملاء: <strong dir="ltr">${v(e.sellerPhone)}</strong></div>
        </div>
      </div>
      <div class="order-badge">
        <div class="ord-label">${u?"بوليصة شحن":w?"فاتورة ضريبية مبسطة":"بوليصة + فاتورة"}</div>
        <div class="ord-num" dir="ltr">#${v(e.orderNumber)}</div>
        <div class="ord-inv" dir="ltr">${v(e.invoiceNumber)}</div>
        <div class="ord-date">${v(e.issuedAt)}</div>
      </div>
    </header>

    ${w?`
    <section class="waybill">
      <div class="cust-main">
        <div><span class="lbl">العميل:</span> <strong>${v(e.buyerName)}</strong> — <strong dir="ltr">${v(e.buyerPhone)}</strong></div>
        <div><span class="lbl">العنوان:</span> ${v(e.buyerAddress)}</div>
        <div><span class="lbl">السجل التجاري:</span> <strong dir="ltr">${v(e.commercialRegister)}</strong> | <span class="lbl">الرقم الضريبي:</span> <strong dir="ltr">${v(e.taxId)}</strong></div>
      </div>
    </section>`:`
    <section class="waybill">
      <div class="dest-row">
        <span class="dest-pill">${v(P.join(" — ")||"مصر")}</span>
        ${n.courier_name?`<span class="courier-pill">الشحن: ${v(n.courier_name)}</span>`:""}
      </div>
      <div class="cust-grid">
        <div class="cust-main">
          <div><span class="lbl">المستلم:</span> <strong>${v(e.buyerName)}</strong></div>
          <div><span class="lbl">الهاتف:</span> <strong dir="ltr">${v(e.buyerPhone)}</strong>${F?` / <strong dir="ltr">${v(F)}</strong>`:""}</div>
          <div><span class="lbl">العنوان:</span> ${v(e.buyerAddress)}</div>
          ${L?`<div class="notes">${v(L)}</div>`:""}
        </div>
      </div>
      <div class="collect-box ${g?"paid":"cod"}">
        <div class="collect-label">${g?"حالة الدفع: مدفوع مسبقاً":k?"المتبقي المطلوب تحصيله عند الاستلام":"المبلغ المطلوب تحصيله عند الاستلام"}</div>
        <div class="collect-val">${g?"0 ج.م (مدفوع بالكامل)":`${T.toLocaleString("en-US")} ج.م`}</div>
        <div class="collect-method">${v(e.paymentMethodLabel)}${k?` · العربون: ${B.toLocaleString("en-US")} ج.م (${n.payment_status==="deposit_paid"?"مدفوع ✓":"قيد المراجعة"})`:""}</div>
      </div>
    </section>`}

    <section class="items-sec">
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>المنتج (${(n.items||[]).reduce((l,s)=>l+Math.max(1,Number(s.quantity||1)),0)} قطعة)</th>
            <th>ك</th>
            ${r.show_prices&&!u?"<th>الإجمالي</th>":""}
          </tr>
        </thead>
        <tbody>${H}</tbody>
      </table>
    </section>

    ${r.show_prices&&!u?`
    <section class="totals-sec">
      <div class="t-row"><span>المجموع الفرعي:</span><span>${e.subtotal.toLocaleString("en-US")} ج.م</span></div>
      ${e.discount>0?`<div class="t-row"><span>الخصم ${e.couponCode?`(${v(e.couponCode)})`:""}:</span><span>-${e.discount.toLocaleString("en-US")} ج.م</span></div>`:""}
      ${e.vatRate>0?`<div class="t-row"><span>ض.ق.م (${e.vatRate}% مدمجة):</span><span>${e.vatAmount.toLocaleString("en-US")} ج.م</span></div>`:""}
      <div class="t-row"><span>الشحن والتوصيل:</span><span>${e.shippingFee===0?"مجاني":`${e.shippingFee.toLocaleString("en-US")} ج.م`}</span></div>
      <div class="t-row grand"><span>الإجمالي النهائي:</span><span>${e.total.toLocaleString("en-US")} ج.م</span></div>
      ${k?`<div class="t-row"><span>عربون مبدئي (${n.payment_status==="deposit_paid"?"مدفوع":"محجوز"}):</span><span>-${B.toLocaleString("en-US")} ج.م</span></div>
             <div class="t-row"><strong>المتبقي عند الاستلام:</strong><strong>${T.toLocaleString("en-US")} ج.م</strong></div>`:""}
    </section>`:""}

    <footer class="foot">
      <div class="foot-text">
        <div><strong>${v(e.sellerAddress)}</strong></div>
        <div>${v(r.footer_note)}</div>
      </div>
      ${r.show_qr&&e.qrDataUri?`<img class="qr" src="${v(e.qrDataUri)}" alt="QR" />`:""}
    </footer>
  </div>`,J=Array.from({length:r.copies},()=>`<div class="print-page">${D}</div>`).join("");return`<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8" />
<title>JOE STORE - #${v(e.orderNumber)}</title>
<style>
  @page {
    size: ${r.paper_width_mm}mm ${r.paper_height_mm}mm;
    margin: ${r.margin_mm}mm;
  }
  * {
    box-sizing: border-box;
    font-family: 'Cairo', 'Segoe UI', Tahoma, sans-serif;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  html, body {
    margin: 0;
    padding: 0;
    color: #000;
    background: #fff;
    font-size: ${h.toFixed(2)}px;
    line-height: 1.35;
  }
  .print-page {
    width: ${b}mm;
    margin: 0 auto;
    page-break-after: always;
    break-after: page;
  }
  .print-page:last-child {
    page-break-after: auto;
    break-after: auto;
  }
  .sheet {
    border: 1.5px solid #0f172a;
    border-radius: 6px;
    padding: ${t?"6px":"9px"};
    background: #fff;
  }
  .head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    border-bottom: 2px solid #0f172a;
    padding-bottom: 6px;
    margin-bottom: 6px;
  }
  .brand-wrap {
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .logo-box {
    width: ${t?"28px":"36px"};
    height: ${t?"28px":"36px"};
    border-radius: 6px;
    background: #0f172a;
    padding: 3px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  .logo-box img {
    width: 100%;
    height: 100%;
    object-fit: contain;
  }
  .brand-title {
    font-weight: 900;
    font-size: 1.15em;
    letter-spacing: 0.08em;
    color: #0f172a;
  }
  .brand-sub {
    font-size: 0.78em;
    color: #334155;
    font-weight: 700;
  }
  .brand-contact {
    font-size: 0.8em;
    color: #0f172a;
  }
  .order-badge {
    text-align: left;
    flex-shrink: 0;
  }
  .ord-label {
    font-size: 0.72em;
    font-weight: 800;
    background: #f59e0b;
    color: #000;
    padding: 1px 6px;
    border-radius: 4px;
    display: inline-block;
    margin-bottom: 2px;
  }
  .ord-num {
    font-weight: 900;
    font-size: 1.15em;
    font-family: monospace;
  }
  .ord-inv, .ord-date {
    font-size: 0.72em;
    color: #334155;
  }
  .waybill {
    border: 1px solid #cbd5e1;
    border-radius: 5px;
    padding: ${t?"5px":"7px"};
    background: #f8fafc;
    margin-bottom: 6px;
  }
  .dest-row {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 4px;
    margin-bottom: 4px;
  }
  .dest-pill {
    background: #0f172a;
    color: #fff;
    font-weight: 900;
    font-size: 0.95em;
    padding: 2px 7px;
    border-radius: 4px;
  }
  .courier-pill {
    font-size: 0.75em;
    font-weight: 800;
    border: 1px solid #0f172a;
    padding: 1px 5px;
    border-radius: 4px;
  }
  .cust-main {
    font-size: 0.9em;
    line-height: 1.4;
  }
  .cust-main .lbl {
    color: #475569;
    font-weight: 700;
  }
  .notes {
    margin-top: 3px;
    padding: 3px 5px;
    border-right: 2px solid #f59e0b;
    background: #fffbeb;
    font-size: 0.85em;
    font-weight: 700;
  }
  .collect-box {
    margin-top: 5px;
    padding: 4px 6px;
    border-radius: 4px;
    border: 1.5px solid #0f172a;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 4px;
  }
  .collect-box.cod {
    background: #fef3c7;
  }
  .collect-box.paid {
    background: #ecfdf5;
  }
  .collect-label {
    font-size: 0.78em;
    font-weight: 800;
  }
  .collect-val {
    font-size: 1.15em;
    font-weight: 900;
  }
  .collect-method {
    font-size: 0.72em;
    color: #334155;
    width: 100%;
  }
  .items-sec table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.88em;
    margin-bottom: 6px;
  }
  .items-sec th, .items-sec td {
    border-bottom: 1px dashed #cbd5e1;
    padding: ${t?"3px 2px":"4px 4px"};
    text-align: right;
    vertical-align: top;
  }
  .items-sec th {
    background: #e2e8f0;
    font-weight: 900;
    border-bottom: 1.5px solid #0f172a;
  }
  .c-idx { width: 18px; font-family: monospace; color: #475569; }
  .c-qty { width: 28px; text-align: center !important; font-weight: 900; font-family: monospace; }
  .c-price { width: 64px; text-align: left !important; font-weight: 800; white-space: nowrap; }
  .p-title { font-weight: 800; }
  .p-sub { font-size: 0.8em; color: #475569; }
  .totals-sec {
    border-top: 1.5px solid #0f172a;
    padding-top: 4px;
    margin-bottom: 6px;
    font-size: 0.88em;
  }
  .t-row {
    display: flex;
    justify-content: space-between;
    padding: 1.5px 0;
  }
  .t-row.grand {
    border-top: 1.5px solid #0f172a;
    margin-top: 2px;
    padding-top: 3px;
    font-size: 1.12em;
    font-weight: 900;
  }
  .foot {
    border-top: 1px solid #cbd5e1;
    padding-top: 5px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
  }
  .foot-text {
    font-size: 0.74em;
    color: #334155;
    line-height: 1.35;
  }
  .qr {
    width: ${t?"46px":"56px"};
    height: ${t?"46px":"56px"};
    border: 1px solid #0f172a;
    padding: 2px;
    background: #fff;
    flex-shrink: 0;
  }
</style>
</head>
<body>
  ${J}
  ${p!=null&&p.autoPrint?"<script>window.onload = function () { setTimeout(function () { window.print(); }, 180); };<\/script>":""}
</body>
</html>`}function wt(n,c,p){var w;if(typeof window>"u"||typeof document>"u")return!1;if(!(p!=null&&p.useIframe)){const b=tt(n,c,{autoPrint:!0}),h=window.open("","_blank","width=860,height=920");if(h){try{h.opener=null}catch{}return h.document.open(),h.document.write(b),h.document.close(),!0}}const r=tt(n,c,{autoPrint:!1}),e="joe-auto-print-frame";let a=document.getElementById(e);a||(a=document.createElement("iframe"),a.id=e,a.setAttribute("aria-hidden","true"),a.style.position="fixed",a.style.width="0",a.style.height="0",a.style.border="0",a.style.opacity="0",a.style.pointerEvents="none",document.body.appendChild(a));let o=!1;const t=()=>{var b,h;if(!o){o=!0;try{(b=a==null?void 0:a.contentWindow)==null||b.focus(),(h=a==null?void 0:a.contentWindow)==null||h.print()}catch{}}};a.onload=()=>{setTimeout(t,120)};const u=a.contentDocument||((w=a.contentWindow)==null?void 0:w.document);return u?(u.open(),u.write(r),u.close(),setTimeout(t,320),!0):!1}function kt(n){const c=new Date().toISOString();return{id:"sample-print-order",order_number:"JOE-SAMPLE-01",invoice_number:"INV-JOE-SAMPLE-01",customer_name:"عميل تجريبي — أحمد محمود",customer_phone:(n==null?void 0:n.store_phone)||"01554826209",customer_whatsapp:(n==null?void 0:n.store_phone)||"01554826209",governorate:"الدقهلية",city:"المنصورة",address_details:"شارع الإمام محمد عبده - ناصية آمون - برج الأمون الدور 2",landmark:"أمام بوابة الفرع الرئيسي",delivery_instructions:"الاتصال قبل الوصول بـ 15 دقيقة",items:[{product:{id:"sample-1",name_ar:"شاحن Anker 30W GaN أبيض أصلي",name_en:"Anker 30W GaN Charger",sku:"ANK-30W-WHT",price:850},quantity:1,selected_color:"أبيض"},{product:{id:"sample-2",name_ar:"كابل iPhone Anker PowerLine USB-C",name_en:"Anker PowerLine USB-C Cable",sku:"ANK-CBL-240",price:450},quantity:2,selected_color:"أسود"}],subtotal:1750,shipping_fee:60,discount:100,coupon_code:"JOE100",total:1710,payment_method:"cod",payment_status:"unpaid",order_status:"confirmed",whatsapp_notification_sent:!1,created_at:c,updated_at:c}}const Nt=({order:n,settings:c,onClose:p})=>{const{formatPrice:r}=rt();G.useEffect(()=>{if(!n)return;const a=o=>{o.key==="Escape"&&p()};return window.addEventListener("keydown",a),()=>window.removeEventListener("keydown",a)},[n,p]);const e=G.useMemo(()=>n?nt(n,c):null,[n,c]);return!n||!e?null:m.jsx("div",{onClick:p,className:"fixed inset-0 z-50 bg-black/80 backdrop-blur-sm overflow-y-auto p-4 flex items-center justify-center font-cairo",children:m.jsxs("div",{role:"dialog","aria-modal":"true","aria-label":`فاتورة إلكترونية ${e.invoiceNumber}`,onClick:a=>a.stopPropagation(),className:"w-full max-w-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-3xl shadow-2xl overflow-hidden text-slate-900 dark:text-slate-100",children:[m.jsxs("div",{className:"p-4 sm:p-5 bg-slate-50 dark:bg-slate-800/80 border-b border-slate-200 dark:border-slate-700 flex items-center justify-between gap-3",children:[m.jsxs("div",{className:"flex items-center gap-2.5",children:[m.jsx("div",{className:"w-9 h-9 rounded-xl bg-amber-500/15 text-amber-700 flex items-center justify-center",children:m.jsx(st,{className:"w-5 h-5"})}),m.jsxs("div",{children:[m.jsx("h2",{className:"font-black text-sm sm:text-base",children:"فاتورة إلكترونية معتمدة"}),m.jsxs("p",{className:"text-[11px] text-slate-500 font-mono",dir:"ltr",children:[e.invoiceNumber," • #",e.orderNumber]})]})]}),m.jsxs("div",{className:"flex flex-wrap items-center gap-2",children:[m.jsxs("button",{type:"button",onClick:()=>wt(n,c),className:"px-3 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-amber-400 font-black text-xs inline-flex items-center gap-1.5",title:"طباعة بالمقاس المضبوط للطابعة الحرارية / البوليصة",children:[m.jsx(V,{className:"w-4 h-4"}),m.jsx("span",{children:"طباعة بوليصة الفرع"})]}),m.jsxs("button",{type:"button",onClick:()=>xt(e),className:"px-3.5 py-2 rounded-xl bg-amber-500 hover:bg-amber-400 text-black font-black text-xs inline-flex items-center gap-1.5",children:[m.jsx(V,{className:"w-4 h-4"}),m.jsx("span",{children:"طباعة A4 / حفظ PDF"})]}),m.jsx("button",{type:"button",onClick:p,"aria-label":"إغلاق الفاتورة",className:"p-2 rounded-xl bg-white dark:bg-slate-700 border border-slate-200 dark:border-slate-600 text-slate-600 dark:text-slate-200 hover:text-slate-900",children:m.jsx(at,{className:"w-4 h-4"})})]})]}),m.jsxs("div",{className:"p-5 sm:p-6 space-y-5 max-h-[80vh] overflow-y-auto text-xs",children:[m.jsxs("div",{className:"flex flex-col sm:flex-row justify-between gap-4 border-b border-slate-200 dark:border-slate-700 pb-4",children:[m.jsxs("div",{className:"space-y-1 text-slate-600 dark:text-slate-300",children:[m.jsx("p",{className:"text-sm font-black text-slate-900 dark:text-white",children:e.sellerName}),m.jsxs("p",{children:["تاريخ الإصدار: ",e.issuedAt]}),m.jsxs("p",{children:["السجل التجاري: ",m.jsx("strong",{className:"font-mono text-slate-900 dark:text-white",children:e.commercialRegister})," • ","الرقم الضريبي: ",m.jsx("strong",{className:"font-mono text-slate-900 dark:text-white",children:e.taxId})]}),m.jsxs("p",{children:[e.sellerAddress," — هاتف: ",e.sellerPhone]})]}),e.qrDataUri&&m.jsxs("div",{className:"shrink-0 flex flex-col items-center gap-1",children:[m.jsx("img",{src:e.qrDataUri,alt:"رمز التحقق السريع QR",className:"w-24 h-24 rounded-xl border border-slate-200 bg-white p-1"}),m.jsx("span",{className:"text-[10px] text-slate-500",children:"QR تحقق رقمي"})]})]}),m.jsxs("div",{className:"grid grid-cols-1 sm:grid-cols-2 gap-3",children:[m.jsxs("div",{className:"p-3.5 rounded-2xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 space-y-1",children:[m.jsx("p",{className:"font-bold text-slate-900 dark:text-white",children:"بيانات العميل"}),m.jsx("p",{children:e.buyerName}),m.jsx("p",{dir:"ltr",className:"text-end font-mono",children:e.buyerPhone}),m.jsx("p",{className:"text-slate-600 dark:text-slate-300",children:e.buyerAddress})]}),m.jsxs("div",{className:"p-3.5 rounded-2xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 space-y-1",children:[m.jsx("p",{className:"font-bold text-slate-900 dark:text-white",children:"حالة السداد"}),m.jsx("p",{children:e.paymentMethodLabel}),m.jsx("p",{className:"font-bold text-emerald-700 dark:text-emerald-400",children:e.paymentStatusLabel})]})]}),m.jsx("div",{className:"overflow-x-auto rounded-2xl border border-slate-200 dark:border-slate-700",children:m.jsxs("table",{className:"w-full text-right",children:[m.jsx("thead",{className:"bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200",children:m.jsxs("tr",{children:[m.jsx("th",{className:"p-2.5",children:"#"}),m.jsx("th",{className:"p-2.5",children:"المنتج"}),m.jsx("th",{className:"p-2.5",children:"الكمية"}),m.jsx("th",{className:"p-2.5",children:"سعر الوحدة"}),m.jsx("th",{className:"p-2.5",children:"الإجمالي"})]})}),m.jsx("tbody",{className:"divide-y divide-slate-200 dark:divide-slate-700",children:e.items.map((a,o)=>m.jsxs("tr",{children:[m.jsx("td",{className:"p-2.5 font-mono",children:o+1}),m.jsxs("td",{className:"p-2.5",children:[m.jsx("p",{className:"font-bold text-slate-900 dark:text-white",children:a.name}),a.variant&&m.jsx("p",{className:"text-[11px] text-slate-500",children:a.variant})]}),m.jsx("td",{className:"p-2.5 font-mono",children:a.quantity}),m.jsx("td",{className:"p-2.5 font-outfit",children:r(a.unitPrice)}),m.jsx("td",{className:"p-2.5 font-outfit font-bold",children:r(a.lineTotal)})]},o))})]})}),m.jsxs("div",{className:"sm:w-72 sm:mr-auto p-4 rounded-2xl bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 space-y-1.5",children:[m.jsxs("div",{className:"flex justify-between",children:[m.jsx("span",{className:"text-slate-600 dark:text-slate-300",children:"المجموع الفرعي:"}),m.jsx("span",{className:"font-outfit font-semibold",children:r(e.subtotal)})]}),e.discount>0&&m.jsxs("div",{className:"flex justify-between text-emerald-700 dark:text-emerald-400 font-semibold",children:[m.jsxs("span",{children:["الخصم ",e.couponCode?`(${e.couponCode})`:"",":"]}),m.jsxs("span",{className:"font-outfit",children:["-",r(e.discount)]})]}),e.vatRate>0&&m.jsxs(m.Fragment,{children:[m.jsxs("div",{className:"flex justify-between",children:[m.jsx("span",{className:"text-slate-600 dark:text-slate-300",children:"الصافي قبل الضريبة:"}),m.jsx("span",{className:"font-outfit",children:r(e.preVatSubtotal)})]}),m.jsxs("div",{className:"flex justify-between",children:[m.jsxs("span",{className:"text-slate-600 dark:text-slate-300",children:["ضريبة القيمة المضافة (",e.vatRate,"%):"]}),m.jsx("span",{className:"font-outfit",children:r(e.vatAmount)})]})]}),m.jsxs("div",{className:"flex justify-between",children:[m.jsx("span",{className:"text-slate-600 dark:text-slate-300",children:"الشحن والتوصيل:"}),m.jsx("span",{className:"font-outfit",children:e.shippingFee===0?"مجاني":r(e.shippingFee)})]}),m.jsxs("div",{className:"flex justify-between pt-2 border-t border-slate-200 dark:border-slate-700 text-sm font-black",children:[m.jsx("span",{children:"الإجمالي النهائي:"}),m.jsx("span",{className:"font-outfit text-amber-700 dark:text-amber-400",children:r(e.total)})]}),n.payment_scope==="deposit"&&Number(n.deposit_amount||0)>0&&m.jsxs(m.Fragment,{children:[m.jsxs("div",{className:"flex justify-between text-emerald-700 dark:text-emerald-400 font-bold",children:[m.jsx("span",{children:"عربون مبدئي:"}),m.jsxs("span",{className:"font-outfit",children:["-",r(Number(n.deposit_amount))]})]}),m.jsxs("div",{className:"flex justify-between font-black text-slate-900 dark:text-white",children:[m.jsx("span",{children:"المتبقي عند الاستلام:"}),m.jsx("span",{className:"font-outfit",children:r(Number(n.remaining_amount??Math.max(0,n.total-Number(n.deposit_amount))))})]})]})]}),m.jsxs("p",{className:"text-[11px] text-slate-500 flex items-center gap-1.5",children:[m.jsx(it,{className:"w-4 h-4 text-emerald-600 shrink-0"}),m.jsx("span",{children:"هذه الفاتورة الإلكترونية موثقة رقمياً وتُستخدم لمراجعة الضمان أو الاستبدال."})]})]})]})})};export{Nt as I,Z as P,tt as a,kt as b,wt as p,bt as r};
