window.__MOUNT_COMEDY_SEARCH = function(root) {
var T0=performance.now(),$=function(i){return root.querySelector("#"+i)},T={};
var M=window.__SHOWS,PE=window.__PEOPLE,TM=window.__TAGMETA,CATS=TM.cats,TAGGED={},ACT={},SEAS={},VIDEOS=window.__EPISODE_VIDEOS||{};
TM.seasons.forEach(function(x){TAGGED[x]=1});
M.shows.forEach(function(s){s.seasons.forEach(function(z){SEAS[z.id]={show:s,season:z};z.episodes.forEach(function(e){e.acts.forEach(function(a,i){ACT[a.id]=a;a.show=s;a.sea=z;a.epo=e;a.idx=i})})})});
PE.forEach(function(x){x.names=[x.n].concat(x.al).map(function(n){return n.toLowerCase()})});
var F={},VER=0,timer=0,LOADS={};
var ACTP={};PE.forEach(function(x){x.a.forEach(function(id){(ACTP[id]=ACTP[id]||[]).push(x.n)})});
function showOf(id){return M.shows.filter(function(s){return s.id===id})[0]}
function esc(s){return s.replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function load(src){return LOADS[src]||(LOADS[src]=new Promise(function(ok,no){var s=document.createElement("script");s.src=new URL((window.__SEARCH_ASSET_BASE||"/search/")+src,location.origin).href;s.onload=ok;s.onerror=function(){no(new Error("加载失败 "+src))};document.head.appendChild(s)}))}
function normQ(q){return q.trim().replace(/(?<=[^\x00-\x7f]) +(?=[^\x00-\x7f])/g,"").toLowerCase()}
function terms(q){return normQ(q).split(/\s+/).filter(Boolean)}
function hlRe(ts,loose){if(!ts.length)return null;return new RegExp(ts.map(function(t){var c=Array.from(t).map(function(x){return x.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")});return loose?c.join("\\s*"):c.join("")}).join("|"),"gi")}
function mark(s,re){if(!re)return esc(s);var o="",p=0,m;re.lastIndex=0;while((m=re.exec(s))){if(!m[0]){re.lastIndex++;continue}o+=esc(s.slice(p,m.index))+"<mark>"+esc(m[0])+"</mark>";p=m.index+m[0].length}return o+esc(s.slice(p))}
function seaOf(aid){return aid.split("-").slice(0,2).join("-")}
var SI={},TG={};
function scope(actSet){var ids=[],have={};if(actSet)for(var k in actSet)have[seaOf(k)]=1;M.shows.forEach(function(s){if(F.s&&F.s!==s.id)return;s.seasons.forEach(function(z){if(F.z&&F.z!==z.id)return;if(actSet&&!have[z.id])return;ids.push(z.id)})});return ids}
function ensure(ids,tags){return Promise.all(ids.map(function(id){var a=SI[id]?null:load("data/js/search/"+id+".js").then(function(){var d=window.__SI[id];d.L=d.b.map(function(x){return x.toLowerCase()});SI[id]=d});
var b=(tags&&TAGGED[id]&&!TG[id])?load("data/js/tags/"+id+".js").then(function(){var t=window.__TG[id];t.forEach(function(e){if(e)e.low=(e[0].map(function(i){return CATS[i].name}).concat(e[1])).join(" ").toLowerCase()});TG[id]=t}):null;return Promise.all([a,b])}))}
function actOf(d,bi){var a=d.a,lo=0,hi=a.length-1;while(lo<hi){var m=(lo+hi+1)>>1;if(a[m][1]<=bi)lo=m;else hi=m-1}return a[lo]}
/* ---------- 演员 ---------- */
function matchPeople(p){p=normQ(p);var ex=PE.filter(function(x){return x.names.indexOf(p)>=0});if(ex.length)return{list:ex,exact:true};return{list:PE.filter(function(x){return x.names.some(function(n){return n.indexOf(p)>=0})}),exact:false}}
/* ---------- 可点击的名字 ---------- */
function link(attr,val,label,cls){return'<a tabindex="0"'+(cls?' class="'+cls+'"':"")+" data-"+attr+'="'+esc(val)+'">'+esc(label)+"</a>"}
function performerLinks(a){var names=(ACTP[a.id]||[]).filter(function(n,_,all){return n.indexOf("（")>=0||!all.some(function(o){return o!==n&&n.indexOf(o)>=0})});
if(!names.length)return esc(a.performer);if(names.length===1)return link("p",names[0],a.performer);return names.map(function(n){return link("p",n,n)}).join("、")}
function showLink(a){return link("s",a.show.id,a.show.name)}
function seasonLink(a){return link("z",a.sea.id,"第"+a.sea.season+"季")}
function episodeLink(e){return link("e",e.id,"第"+e.episode+"期")}
function inEp(aid){return!F.e||aid.indexOf(F.e+"-")===0}
/* ---------- 当前筛选 ---------- */
function filterBar(){var f=[];if(!F.a){if(F.p)f.push(["p","演员",F.p]);if(F.c)f.push(["c","主题",F.c]);if(F.s&&showOf(F.s))f.push(["s","节目",showOf(F.s).name]);if(F.z&&SEAS[F.z])f.push(["z","季",(F.s?"":SEAS[F.z].show.name+" ")+SEAS[F.z].season.label]);if(F.e)f.push(["e","期","第"+Number(F.e.split("-e")[1])+"期"])}
var el=$("active");el.hidden=!f.length;el.innerHTML=f.length?'<span>正在看</span>'+f.map(function(x){return'<button type="button" data-x="'+x[0]+'" aria-label="去掉筛选 '+x[1]+"："+esc(x[2])+'">'+x[1]+"："+esc(x[2])+' <span aria-hidden="true">×</span></button>'}).join("")+'<button type="button" class="clear-all" data-x="all">清除全部</button>':""}
/* 输入的是演员 / 节目 / 季 / 主题名时，直接给出对应列表的入口 */
function suggestions(q){var n=normQ(q).replace(/\s+/g,"");if(!n||F.p||F.s||F.z)return"";var h=[];
var has=function(x){var v=x.toLowerCase().replace(/\s+/g,"");return v===n||(n.length>1&&v.indexOf(n)>=0)};
PE.filter(function(x){return x.names.some(has)}).sort(function(a,b){return(b.names.indexOf(n)>=0)-(a.names.indexOf(n)>=0)||b.a.length-a.a.length}).slice(0,8).forEach(function(x){h.push(link("p",x.n,"演员 "+x.n+" · "+x.a.length+" 场","chip"))});
M.shows.forEach(function(s){if(has(s.name))h.push(link("s",s.id,"节目 "+s.name,"chip"));if(n.indexOf("季")>=0)s.seasons.forEach(function(z){if(has(s.name+z.label))h.push(link("z",z.id,s.name+" "+z.label,"chip"))})});
if(!F.c)CATS.forEach(function(c){if(has(c.name))h.push(link("c",c.name,"主题 "+c.name,"chip"))});
return h.length?'<div class="suggest">'+h.join("")+"</div>":""}
/* ---------- 检索 ---------- */
var R=[],shown=0;
function run(){var v=VER,c=F,q=c.q||"",ts=terms(q),p=(c.p||"").trim(),pm=p?matchPeople(p):null;
if(pm&&!pm.list.length){$("out").innerHTML="";$("stat").textContent="没有找到名字包含“"+p+"”的演员";return Promise.resolve()}
var actSet=null;if(pm){actSet={};pm.list.forEach(function(x){x.a.forEach(function(id){actSet[id]=1})})}
if(!ts.length&&!c.c){if(pm)return peopleView(pm,actSet);$("stat").textContent="";browse();return Promise.resolve()}
var ids=scope(actSet),catI=-1;if(c.c){catI=CATS.map(function(x){return x.name}).indexOf(c.c);ids=ids.filter(function(i){return TAGGED[i]})}
var sug=suggestions(q);$("out").innerHTML=sug;
var t0=performance.now();$("stat").textContent="检索中…";
return ensure(ids,true).then(function(){if(v!==VER)return;var t1=performance.now();R=[];
ids.forEach(function(id){var d=SI[id],L=d.L,A=d.a,tg=TG[id];for(var k=0;k<A.length;k++){if(actSet&&!actSet[A[k][0]]||!inEp(A[k][0]))continue;var from=A[k][1],to=k+1<A.length?A[k+1][1]:L.length;
for(var i=from;i<to;i++){var e=tg&&tg[i];if(catI>=0&&(!e||e[0].indexOf(catI)<0))continue;var kind=0;
if(ts.length){var s=L[i],okT=true;for(var m=0;m<ts.length;m++){if(s.indexOf(ts[m])<0){okT=false;break}}
if(okT)kind=1;else if(e){var okG=true;for(var m2=0;m2<ts.length;m2++){if(s.indexOf(ts[m2])<0&&e.low.indexOf(ts[m2])<0){okG=false;break}}if(okG)kind=2}
if(!kind)continue}else kind=2;
R.push([id,i,kind])}}});
var n1=0;R.forEach(function(r){if(r[2]===1)n1++});R.sort(function(a,b){return a[2]-b[2]});
var t2=performance.now(),na={};R.forEach(function(r){na[actOf(SI[r[0]],r[1])[0]]=1});shown=0;
var rec={query:q,performer:p,topic:c.c||"",shards:ids.length,loadIndexMs:Math.round(t1-t0),scanMs:Math.round(t2-t1),totalMs:Math.round(t2-t0),results:R.length,textHits:n1,topicHits:R.length-n1};
if(!T.firstSearch)T.firstSearch=rec;T.lastSearch=rec;sync();
$("stat").textContent=R.length?"命中 "+R.length+" 个段子（原文提到 "+n1+" · 主题相关 "+(R.length-n1)+"），分布在 "+Object.keys(na).length+" 场":"";
more()}).catch(function(err){if(v!==VER)return;LOADS={};$("stat").textContent="检索失败，请刷新页面后重试。";console.error(err)})}
function more(){var o=$("out"),ts=terms(F.q||""),re=hlRe(ts,false),b=$("more");if(b)b.remove();var h="";
for(var n=0;n<100&&shown<R.length;n++,shown++){var r=R[shown],d=SI[r[0]],ba=actOf(d,r[1]),a=ACT[ba[0]],bn=r[1]-ba[1]+1,s=d.b[r[1]],e=TG[r[0]]&&TG[r[0]][r[1]],p=0;
if(r[2]===1){var lo=d.L[r[1]];p=-1;for(var k=0;k<ts.length;k++){var x=lo.indexOf(ts[k]);if(x>=0&&(p<0||x<p))p=x}if(p<0)p=0}
var st=Math.max(0,p-60),sn=(st?"…":"")+s.slice(st,st+170)+(st+170<s.length?"…":"");
h+='<div class="res"><div><span class="bd k'+r[2]+'">'+(r[2]===1?"原文提到":"主题相关")+'</span>'+performerLinks(a)+' · <a tabindex="0" data-a="'+a.id+'" data-b="'+bn+'">'+esc(a.topic)+'</a> <span class="mu">'+showLink(a)+" "+seasonLink(a)+" 第"+a.epo.episode+"期 · 第"+bn+" 段</span></div>";
if(e)h+='<div class="sum">'+e[0].map(function(i){return link("c",CATS[i].name,CATS[i].name,"chip")}).join("")+e[1].map(function(k){return'<span class="kw">#'+esc(k)+"</span>"}).join("")+"</div>";
h+='<div class="sn" data-a="'+a.id+'" data-b="'+bn+'">'+mark(sn,re)+"</div></div>"}
o.insertAdjacentHTML("beforeend",h);if(shown<R.length){o.insertAdjacentHTML("beforeend",'<p id="more"><button>显示更多（还有 '+(R.length-shown)+' 条）</button></p>');$("more").firstChild.onclick=more}else if(!R.length)o.insertAdjacentHTML("beforeend",'<p class="mu">没有匹配的段子。换个词试试'+($("active").hidden?"":"，或清除上面的筛选")+"。</p>")}
function peopleView(pm,actSet){var ids=Object.keys(actSet).filter(function(id){var a=ACT[id];return(!F.s||a.show.id===F.s)&&(!F.z||a.sea.id===F.z)&&inEp(id)});
ids.sort(function(x,y){var a=ACT[x],b=ACT[y];return M.shows.indexOf(a.show)-M.shows.indexOf(b.show)||a.sea.season-b.sea.season||a.epo.episode-b.epo.episode||a.idx-b.idx});
var h="",one=pm.list.length===1?pm.list[0]:null;
if(one)h+="<h3 style=\"margin:.3em 0\">"+esc(one.n)+(one.g?' <span class="mu">（组合）</span>':"")+"</h3>"+(one.al.length?'<div class="mu">同一人的其他写法：'+one.al.map(esc).join("、")+"</div>":"");
else{h+='<p class="mu">'+(pm.exact?"精确匹配到 ":"名字里包含该字样的有 ")+pm.list.length+" 位，点名字只看某一位：</p><p>"+pm.list.slice(0,80).map(function(x){return link("p",x.n,x.n+" "+x.a.length,"chip")}).join("")+(pm.list.length>80?" …":"")+"</p>"}
var bysz={};ids.forEach(function(id){var a=ACT[id],k=a.show.name+" 第"+a.sea.season+"季";(bysz[k]=bysz[k]||[]).push(a)});
Object.keys(bysz).forEach(function(k){var f=bysz[k][0];h+="<details open><summary><b>"+showLink(f)+" "+seasonLink(f)+'</b> <span class="mu">'+bysz[k].length+" 场</span></summary>"+bysz[k].map(function(a){return'<a tabindex="0" class="al" data-a="'+a.id+'"><span class="ep">第'+a.epo.episode+'期 </span><span class="tt">'+(one?"":esc(a.performer)+" · ")+esc(a.topic)+"</span>"+(a.themes&&a.themes.length?' <span class="mu">'+a.themes.slice(0,3).map(esc).join(" / ")+"</span>":"")+"</a>"}).join("")+"</details>"});
$("out").innerHTML=h||'<p class="mu">所选节目 / 季里没有这位演员的场次。</p>';
$("stat").textContent="共 "+ids.length+" 场"+(pm.list.length>1?"，涉及 "+pm.list.length+" 位演员":"");T.lastPerformer={performer:F.p,people:pm.list.length,acts:ids.length};sync();return Promise.resolve()}
$("out").addEventListener("click",function(e){var t=e.target.closest("[data-a],[data-p],[data-c],[data-s],[data-z],[data-e],a[data-j]");if(!t)return;e.preventDefault();var d=t.dataset;
if(d.j){var el=document.getElementById(d.j);if(el){el.scrollIntoView({block:"start"});Array.prototype.forEach.call(el.children,function(p){p.className="hit"})}return}
if(d.a){if(t.className==="sn"&&String(window.getSelection()))return;if(!F.a){history.scrollRestoration="manual";sessionStorage.setItem("comedy-reader-return-scroll",String(window.scrollY))}var o=Object.assign({},F);o.a=d.a;o.b=d.b||"";setHash(o);return}
sessionStorage.removeItem("comedy-reader-return-scroll");
if(d.c){var n=Object.assign({},F);n.c=d.c;delete n.a;delete n.b;setHash(n)}else if(d.p)setHash({p:d.p});else if(d.s)setHash({s:d.s});else if(d.e){var z=seaOf(d.e);setHash({s:SEAS[z].show.id,z:z,e:d.e})}else setHash({s:SEAS[d.z].show.id,z:d.z});scrollTo(0,0)});
$("out").addEventListener("keydown",function(e){if(e.key==="Enter"&&e.target.matches("a[tabindex]")){e.preventDefault();e.target.click()}});
function videoAnchors(eid){var v=VIDEOS[eid],links=v&&v.official||[];if(!links.length)return'';return'<span class="episode-videos">'+links.map(function(x){var suffix=x.part&&x.part!=="—"?" · "+x.part:"";return'<a href="'+esc(x.url)+'" target="_blank" rel="noopener noreferrer">'+esc(x.platform||"原片")+esc(suffix)+" ↗</a>"}).join("")+"</span>"}
function browse(){var o=$("out"),filtered=!!(F.s||F.z||F.e),themes='<p><b>按主题浏览</b></p><p>'+CATS.map(function(c){return'<a tabindex="0" class="chip" data-c="'+esc(c.name)+'" title="'+esc(c.desc)+'">'+esc(c.name)+(filtered?"":" "+c.n)+"</a>"}).join("")+"</p>",h=filtered?"":themes+"<p><b>按节目浏览</b></p>";
M.shows.filter(function(s){return(!F.s||F.s===s.id)&&(!F.z||SEAS[F.z]&&SEAS[F.z].show===s)}).forEach(function(s){h+="<details"+(filtered?" open":"")+"><summary><b>"+link("s",s.id,s.name)+"</b></summary>";s.seasons.filter(function(z){return!F.z||F.z===z.id}).forEach(function(z){var first=z.episodes[0],seasonVideo=first&&VIDEOS[first.id]&&VIDEOS[first.id].seasonUrl;h+="<details"+(F.z===z.id?" open":"")+"><summary>"+link("z",z.id,z.label)+(seasonVideo?' <a class="season-video" href="'+esc(seasonVideo)+'" target="_blank" rel="noopener noreferrer">官方季页 ↗</a>':"")+"</summary>";z.episodes.filter(function(e){return!F.e||F.e===e.id}).forEach(function(e){h+='<details'+(F.e?" open":"")+'><summary>'+episodeLink(e)+' <span class="mu">'+e.acts.length+' 场</span></summary>'+videoAnchors(e.id)+'<div class="acts'+(F.e?" full":"")+'">';e.acts.forEach(function(a){h+='<a tabindex="0" data-a="'+a.id+'" title="'+esc(a.topic)+'">'+esc(a.performer+(F.e?"："+a.topic:""))+"</a>"});h+="</div></details>"});h+="</details>"});h+="</details>"});o.innerHTML=filtered?h+themes:h}
function epId(aid){return aid.replace(/-p\d+$/,"")}
function loadEp(eid){if(window.__EP&&window.__EP[eid])return Promise.resolve(window.__EP[eid]);return load("data/js/episodes/"+eid+".js").then(function(){return window.__EP[eid]})}
function reader(aid,bn,q){var a=ACT[aid];if(!a){return}var t0=performance.now();$("stat").textContent="加载全文…";
var v=VER;return loadEp(epId(aid)).then(function(ep){if(v!==VER)return;var act=ep.acts.filter(function(x){return x.id===aid})[0],re=hlRe(terms(q||""),true);
var sib=a.epo.acts,i=a.idx,nav='<div class="nav"><a tabindex="0" id="bk">← 返回</a>'+(i>0?'<a tabindex="0" data-a="'+sib[i-1].id+'">← 上一场</a>':"")+(i<sib.length-1?'<a tabindex="0" data-a="'+sib[i+1].id+'">下一场 →</a>':"")+'</div>';
var tagged=act.bits.some(function(b){return b.cats&&b.cats.length});
var h=nav+'<h2 class="rt">'+performerLinks(a)+"："+esc(act.topic)+'</h2><div class="rmeta">'+showLink(a)+" · "+seasonLink(a)+" · "+episodeLink(a.epo)+"</div>";
h+='<div id="rd">';
act.bits.forEach(function(b){h+='<div id="'+b.id+'" class="bit">'+b.text.split("\n").map(function(line){return'<div class="line">'+mark(line,re)+'</div>'}).join("")+"</div>"});
h+="</div>";
var episodeVideos=VIDEOS[epId(aid)],actVideo=episodeVideos&&episodeVideos.acts&&episodeVideos.acts[aid];if(episodeVideos){var originalLinks=episodeVideos.official||[];h+='<div class="timebox" aria-label="本期原片入口"><b>本期原片 · '+esc(a.show.name)+' 第'+a.sea.season+'季 第'+a.epo.episode+'期</b>'+originalLinks.map(function(v){var suffix=v.part&&v.part!=="—"?" · "+v.part:"";return'<a href="'+esc(v.url)+'" target="_blank" rel="noopener noreferrer">'+esc(v.platform||"原片")+esc(suffix)+' ↗</a>'}).join("");if(actVideo&&actVideo.official){h+=actVideo.official.map(function(v){var suffix=v.part&&v.part!=="—"?" · "+v.part:"";return'<a href="'+esc(v.url)+'" target="_blank" rel="noopener noreferrer">'+esc(v.platform||"原片")+" · "+esc(v.title||"单场补充入口")+esc(suffix)+' ↗</a>'}).join("")}if(actVideo&&actVideo.url){var sec=actVideo.start||0,mm=String(Math.floor(sec/60)).padStart(2,"0"),ss=String(sec%60).padStart(2,"0"),url=actVideo.url+(actVideo.url.indexOf("?")>=0?"&":"?")+"t="+sec+"s";h+='<a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">YouTube 对照时点 · '+mm+':'+ss+' ↗</a>'}h+='</div>'}
var timepoints=(window.__TIMEPOINTS&&window.__TIMEPOINTS[act.id])||[];if(timepoints.length){h+='<div class="timebox" aria-label="本场已核实的视频时点"><b>视频时点 · 独立资料区</b>'+timepoints.map(function(t){return'<a href="'+esc(t.href)+'" target="_blank" rel="noopener noreferrer">'+esc(t.label)+' ↗</a>'+(t.note?'<span class="mu">'+esc(t.note)+'</span>':'')}).join("")+'</div>'}
if(tagged){var kw=function(k){return'<span class="kw">#'+esc(k)+"</span>"},more=act.kwsMore||[];
h+='<details class="tgbox"><summary>本场主题与标签</summary><div><b>本场主要主题</b>　'+act.themes.map(function(c){return link("c",c,c,"chip")}).join("")+'</div><div style="margin-top:6px"><b>代表标签</b>　'+(act.kws||[]).map(kw).join("")+(more.length?'<details style="display:inline-block;vertical-align:top;margin-left:6px"><summary>其余 '+more.length+' 个标签</summary>'+more.map(kw).join("")+'</details>':"")+'</div></details>'}
h+='<div class="mu">'+act.bitCount+" 个段子 · "+act.chars+" 字 · "+act.id+"</div>";
$("out").innerHTML=h;$("stat").textContent=act.title+"（全文加载 "+(performance.now()-t0).toFixed(0)+" ms）";
var el=bn&&$(aid+"-b"+(bn<10?"0":"")+bn);if(el){el.scrollIntoView({block:"center"});Array.prototype.forEach.call(el.children,function(p){p.className="hit"})}else scrollTo(0,0);
$("bk").onclick=function(){if(window.__COMEDY_GLOBAL_QUERY){var q=window.__COMEDY_GLOBAL_QUERY;window.__COMEDY_GLOBAL_QUERY="";setHash({q:q})}else history.back()}})}
function sync(){$("timing").textContent=JSON.stringify(T);window.__T=T}
function toHash(o){var s=[];["q","p","c","s","z","e","a","b"].forEach(function(k){if(o[k]&&String(o[k]).trim())s.push(k+"="+encodeURIComponent(o[k]))});return"#"+s.join("&")}
function setHash(o){var h=toHash(o);if(h===location.hash||(h==="#"&&!location.hash))route();else location.hash=h}
function parse(){var raw=location.hash.slice(1);if(raw.indexOf("global-act-")===0){var q=sessionStorage.getItem("comedy-global-search-query")||"";sessionStorage.removeItem("comedy-global-search-query");window.__COMEDY_GLOBAL_QUERY=q;return{q:q,a:raw.slice("global-act-".length)}}var o={};raw.split("&").forEach(function(p){var i=p.indexOf("=");if(i>0)try{o[p.slice(0,i)]=decodeURIComponent(p.slice(i+1))}catch(e){}});return o}
function route(){clearTimeout(timer);VER++;F=parse();if(normQ($("q").value)!==normQ(F.q||""))$("q").value=F.q||"";root.dataset.reading=F.a?"true":"false";filterBar();
if(F.a)reader(F.a,+F.b||0,F.q);else run().then(function(){var y=sessionStorage.getItem("comedy-reader-return-scroll");if(y!==null){sessionStorage.removeItem("comedy-reader-return-scroll");history.scrollRestoration="manual";setTimeout(function(){requestAnimationFrame(function(){scrollTo(0,+y)})},100)}})}
/* 输入即搜：改写当前地址，不为每个字新增历史记录；在全文页里输入则新增一条，方便返回 */
function typed(){var o=Object.assign({},F),q=$("q").value;if(q===(F.q||""))return;o.q=q;if(F.a){delete o.a;delete o.b;setHash(o);return}
var h=toHash(o);history.replaceState(history.state,"",h==="#"?location.pathname+location.search:h);route()}
$("q").addEventListener("input",function(e){clearTimeout(timer);if(!e.isComposing)timer=setTimeout(typed,200)});
$("q").addEventListener("compositionend",function(){clearTimeout(timer);timer=setTimeout(typed,200)});
$("form").addEventListener("submit",function(e){e.preventDefault();clearTimeout(timer);typed();$("q").blur()});
$("active").addEventListener("click",function(e){var b=e.target.closest("button[data-x]");if(!b)return;var o=Object.assign({},F),k=b.dataset.x;if(k==="all")o={q:F.q};else{delete o[k];if(k==="s"){delete o.z;delete o.e}if(k==="z")delete o.e}setHash(o)});
window.addEventListener("hashchange",route);route();T.loadMs=Math.round(performance.now()-T0);sync();
return function(){VER++;clearTimeout(timer);window.removeEventListener("hashchange",route)};
};
