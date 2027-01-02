window.__MOUNT_COMEDY_SEARCH = function(root) {
var T0=performance.now(),$=function(i){return root.querySelector("#"+i)},T={};
var M=window.__SHOWS,PE=window.__PEOPLE,TM=window.__TAGMETA,CATS=TM.cats,TAGGED={},ACT={},SEAS={},VIDEOS=window.__EPISODE_VIDEOS||{};
TM.seasons.forEach(function(x){TAGGED[x]=1});
M.shows.forEach(function(s){s.seasons.forEach(function(z){SEAS[z.id]={show:s,season:z};z.episodes.forEach(function(e){e.acts.forEach(function(a,i){ACT[a.id]=a;a.show=s;a.sea=z;a.epo=e;a.idx=i})})})});
PE.forEach(function(x){x.names=[x.n].concat(x.al).map(function(n){return n.toLowerCase()})});
var fs=$("fs"),fz=$("fz"),cs=$("c");
M.shows.forEach(function(s){var o=document.createElement("option");o.value=s.id;o.textContent=s.name;fs.appendChild(o)});
CATS.forEach(function(c){var o=document.createElement("option");o.value=c.name;o.textContent=c.name+(c.n?"（"+c.n+"）":"");cs.appendChild(o)});
function fillSeasons(){var v=fz.value;fz.innerHTML='<option value="">全部季</option>';M.shows.forEach(function(s){if(fs.value&&fs.value!==s.id)return;s.seasons.forEach(function(z){var o=document.createElement("option");o.value=z.id;o.textContent=(fs.value?"":s.name+" ")+z.label+(z.tagged?"（有主题标签）":"");fz.appendChild(o)})});fz.value=v}
fillSeasons();fs.onchange=function(){fz.value="";fillSeasons();go()};fz.onchange=go;cs.onchange=go;
function esc(s){return s.replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function load(src){return new Promise(function(ok,no){var s=document.createElement("script");s.src=new URL((window.__SEARCH_ASSET_BASE||"/search/")+src,location.origin).href;s.onload=ok;s.onerror=function(){no(new Error("加载失败 "+src))};document.head.appendChild(s)})}
function normQ(q){return q.trim().replace(/(?<=[^\x00-\x7f]) +(?=[^\x00-\x7f])/g,"").toLowerCase()}
function terms(q){return normQ(q).split(/\s+/).filter(Boolean)}
function hlRe(ts,loose){if(!ts.length)return null;return new RegExp(ts.map(function(t){var c=Array.from(t).map(function(x){return x.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")});return loose?c.join("\\s*"):c.join("")}).join("|"),"gi")}
function mark(s,re){if(!re)return esc(s);var o="",p=0,m;re.lastIndex=0;while((m=re.exec(s))){if(!m[0]){re.lastIndex++;continue}o+=esc(s.slice(p,m.index))+"<mark>"+esc(m[0])+"</mark>";p=m.index+m[0].length}return o+esc(s.slice(p))}
function seaOf(aid){return aid.split("-").slice(0,2).join("-")}
var SI={},TG={};
function scope(actSet){var ids=[],have={};if(actSet)for(var k in actSet)have[seaOf(k)]=1;M.shows.forEach(function(s){if(fs.value&&fs.value!==s.id)return;s.seasons.forEach(function(z){if(fz.value&&fz.value!==z.id)return;if(actSet&&!have[z.id])return;ids.push(z.id)})});return ids}
function ensure(ids,tags){return Promise.all(ids.map(function(id){var a=SI[id]?null:load("data/js/search/"+id+".js").then(function(){var d=window.__SI[id];d.L=d.b.map(function(x){return x.toLowerCase()});SI[id]=d});
var b=(tags&&TAGGED[id]&&!TG[id])?load("data/js/tags/"+id+".js").then(function(){var t=window.__TG[id];t.forEach(function(e){if(e)e.low=(e[0].map(function(i){return CATS[i].name}).concat(e[1])).join(" ").toLowerCase()});TG[id]=t}):null;return Promise.all([a,b])}))}
function actOf(d,bi){var a=d.a,lo=0,hi=a.length-1;while(lo<hi){var m=(lo+hi+1)>>1;if(a[m][1]<=bi)lo=m;else hi=m-1}return a[lo]}
/* ---------- 演员 ---------- */
function matchPeople(p){p=normQ(p);var ex=PE.filter(function(x){return x.names.indexOf(p)>=0});if(ex.length)return{list:ex,exact:true};return{list:PE.filter(function(x){return x.names.some(function(n){return n.indexOf(p)>=0})}),exact:false}}
$("p").addEventListener("input",function(){var v=normQ(this.value),dl=$("pl");dl.innerHTML="";if(!v)return;var n=0;for(var i=0;i<PE.length&&n<20;i++){if(PE[i].names.some(function(x){return x.indexOf(v)>=0})){var o=document.createElement("option");o.value=PE[i].n;o.label=PE[i].n+"（"+PE[i].a.length+" 场）";dl.appendChild(o);n++}}});
/* ---------- 检索 ---------- */
var R=[],shown=0,CUR={};
function go(){setHash(cur())}
function cur(){return{q:$("q").value,p:$("p").value,c:cs.value,s:fs.value,z:fz.value}}
function scopeText(c){var a=[];if(c.p&&c.p.trim())a.push("演员「"+c.p.trim()+"」");if(c.c)a.push("主题「"+c.c+"」");if(c.q&&c.q.trim())a.push("关键词「"+c.q.trim()+"」");if(c.s)a.push(M.shows.filter(function(s){return s.id===c.s})[0].name);if(c.z)a.push(SEAS[c.z].season.label);return a.join(" · ")}
function run(){var c=cur(),ts=terms(c.q),pm=c.p.trim()?matchPeople(c.p):null;$("out").innerHTML="";CUR=c;
if(pm&&!pm.list.length){$("stat").textContent="没有找到名字包含“"+c.p.trim()+"”的演员（别名见 演员别名表.json / 演员待确认.md）";return Promise.resolve()}
var actSet=null;if(pm){actSet={};pm.list.forEach(function(x){x.a.forEach(function(id){actSet[id]=1})})}
if(!ts.length&&!c.c){if(pm)return peopleView(pm,actSet);$("stat").textContent="共 "+Object.keys(ACT).length+" 场 · 可按演员、主题、关键词检索，或在下方浏览";browse();return Promise.resolve()}
var ids=scope(actSet),catI=-1;if(c.c){catI=CATS.map(function(x){return x.name}).indexOf(c.c);ids=ids.filter(function(i){return TAGGED[i]});if(!ids.length){$("stat").textContent="所选范围里没有匹配的场次。";return Promise.resolve()}}
var t0=performance.now();$("stat").textContent="检索中…";
return ensure(ids,true).then(function(){var t1=performance.now();R=[];
ids.forEach(function(id){var d=SI[id],L=d.L,A=d.a,tg=TG[id];for(var k=0;k<A.length;k++){if(actSet&&!actSet[A[k][0]])continue;var from=A[k][1],to=k+1<A.length?A[k+1][1]:L.length;
for(var i=from;i<to;i++){var e=tg&&tg[i];if(catI>=0&&(!e||e[0].indexOf(catI)<0))continue;var kind=0;
if(ts.length){var s=L[i],okT=true;for(var m=0;m<ts.length;m++){if(s.indexOf(ts[m])<0){okT=false;break}}
if(okT)kind=1;else if(e){var okG=true;for(var m2=0;m2<ts.length;m2++){if(s.indexOf(ts[m2])<0&&e.low.indexOf(ts[m2])<0){okG=false;break}}if(okG)kind=2}
if(!kind)continue}else kind=2;
R.push([id,i,kind])}}});
var n1=0;R.forEach(function(r){if(r[2]===1)n1++});R.sort(function(a,b){return a[2]-b[2]});
var t2=performance.now(),na={};R.forEach(function(r){na[actOf(SI[r[0]],r[1])[0]]=1});shown=0;
var rec={query:c.q,performer:c.p,topic:c.c,shards:ids.length,loadIndexMs:Math.round(t1-t0),scanMs:Math.round(t2-t1),totalMs:Math.round(t2-t0),results:R.length,textHits:n1,topicHits:R.length-n1};
if(!T.firstSearch)T.firstSearch=rec;T.lastSearch=rec;sync();
$("stat").textContent=scopeText(c)+"：命中 "+R.length+" 个段子（原文提到 "+n1+" · 主题相关 "+(R.length-n1)+"），分布在 "+Object.keys(na).length+" 场（"+(t2-t0).toFixed(0)+" ms）";
if(R.length)$("out").insertAdjacentHTML("beforeend",'<p class="mu"><span class="bd k1">原文提到</span>段子原文里有你输入的词　<span class="bd k2">主题相关</span>原文里没有该词，但人工标注的主题 / 关键词命中（全部 11 季均有人工标注）</p>');
more()})}
function more(){var o=$("out"),ts=terms(CUR.q),re=hlRe(ts,false),b=$("more");if(b)b.remove();var h="";
for(var n=0;n<100&&shown<R.length;n++,shown++){var r=R[shown],d=SI[r[0]],ba=actOf(d,r[1]),a=ACT[ba[0]],bn=r[1]-ba[1]+1,s=d.b[r[1]],e=TG[r[0]]&&TG[r[0]][r[1]],p=0;
if(r[2]===1){var lo=d.L[r[1]];p=-1;for(var k=0;k<ts.length;k++){var x=lo.indexOf(ts[k]);if(x>=0&&(p<0||x<p))p=x}if(p<0)p=0}
var st=Math.max(0,p-60),sn=(st?"…":"")+s.slice(st,st+170)+(st+170<s.length?"…":"");
h+='<div class="res"><div><span class="bd k'+r[2]+'">'+(r[2]===1?"原文提到":"主题相关")+'</span><a data-a="'+a.id+'" data-b="'+bn+'">'+esc(a.performer)+" · "+esc(a.topic)+'</a> <span class="mu">'+esc(a.show.name)+" 第"+a.sea.season+"季 第"+a.epo.episode+"期 · 第"+bn+" 段</span></div>";
if(e)h+='<div class="sum">'+e[0].map(function(i){return'<a class="chip" data-c="'+esc(CATS[i].name)+'">'+esc(CATS[i].name)+"</a>"}).join("")+e[1].map(function(k){return'<span class="kw">#'+esc(k)+"</span>"}).join("")+"</div>";
h+='<div class="sn">'+mark(sn,re)+"</div></div>"}
o.insertAdjacentHTML("beforeend",h);if(shown<R.length){o.insertAdjacentHTML("beforeend",'<p id="more"><button>显示更多（还有 '+(R.length-shown)+' 条）</button></p>');$("more").firstChild.onclick=more}else if(!R.length)o.innerHTML='<p class="mu">没有匹配的段子。可以放宽条件，或去掉“主题”“演员”等过滤。</p>'}
function peopleView(pm,actSet){var ids=Object.keys(actSet).filter(function(id){var a=ACT[id];return(!fs.value||a.show.id===fs.value)&&(!fz.value||a.sea.id===fz.value)});
ids.sort(function(x,y){var a=ACT[x],b=ACT[y];return M.shows.indexOf(a.show)-M.shows.indexOf(b.show)||a.sea.season-b.sea.season||a.epo.episode-b.epo.episode||a.idx-b.idx});
var h="",one=pm.list.length===1?pm.list[0]:null;
if(one)h+="<h3 style=\"margin:.3em 0\">"+esc(one.n)+(one.g?' <span class="mu">（组合）</span>':"")+"</h3>"+(one.al.length?'<div class="mu">同一人的其他写法：'+one.al.map(esc).join("、")+"</div>":"");
else{h+='<p class="mu">'+(pm.exact?"精确匹配到 ":"名字里包含该字样的有 ")+pm.list.length+" 位，点名字只看某一位：</p><p>"+pm.list.slice(0,80).map(function(x){return'<a class="chip" data-p="'+esc(x.n)+'">'+esc(x.n)+" "+x.a.length+"</a>"}).join("")+(pm.list.length>80?" …":"")+"</p>"}
var bysz={};ids.forEach(function(id){var a=ACT[id],k=a.show.name+" 第"+a.sea.season+"季";(bysz[k]=bysz[k]||[]).push(a)});
Object.keys(bysz).forEach(function(k){h+="<details open><summary><b>"+esc(k)+"</b> <span class=\"mu\">"+bysz[k].length+" 场</span></summary>"+bysz[k].map(function(a){return'<a class="al" data-a="'+a.id+'">第'+a.epo.episode+"期 · "+(one?"":esc(a.performer)+" · ")+esc(a.topic)+(a.themes&&a.themes.length?' <span class="mu">'+a.themes.slice(0,3).map(esc).join(" / ")+"</span>":"")+"</a>"}).join("")+"</details>"});
$("out").innerHTML=h||'<p class="mu">所选节目 / 季里没有这位演员的场次。</p>';
$("stat").textContent=scopeText(CUR)+"：共 "+ids.length+" 场"+(pm.list.length>1?"，涉及 "+pm.list.length+" 位演员":"")+"（点场次打开全文）";T.lastPerformer={performer:CUR.p,people:pm.list.length,acts:ids.length};sync();return Promise.resolve()}
$("out").addEventListener("click",function(e){if(e.target.closest("a.rl")){sessionStorage.removeItem("comedy-reader-return-scroll");return}var a=e.target.closest("a[data-a]");if(a){e.preventDefault();history.scrollRestoration="manual";sessionStorage.setItem("comedy-reader-return-scroll",String(window.scrollY));var o=cur();o.a=a.dataset.a;o.b=a.dataset.b||"";setHash(o);return}
var j=e.target.closest("a[data-j]");if(j){e.preventDefault();var t=document.getElementById(j.dataset.j);if(t){t.scrollIntoView({block:"start"});Array.prototype.forEach.call(t.children,function(p){p.className="hit"})}return}
var c=e.target.closest("a[data-c]");if(c){e.preventDefault();cs.value=c.dataset.c;go();return}var p=e.target.closest("a[data-p]");if(p){e.preventDefault();$("p").value=p.dataset.p;go()}});
function videoAnchors(eid){var v=VIDEOS[eid],links=v&&v.official||[];if(!links.length)return'';return'<span class="episode-videos">'+links.map(function(x){var suffix=x.part&&x.part!=="—"?" · "+x.part:"";return'<a href="'+esc(x.url)+'" target="_blank" rel="noopener noreferrer">'+esc(x.platform||"原片")+esc(suffix)+" ↗</a>"}).join("")+"</span>"}
function browse(){var o=$("out"),h='<p><b>按主题浏览</b> <span class="mu">（全部 11 季已标注，数字为全部季里该主题的段子数；点一个主题即列出这些段子）</span></p><p>'+CATS.map(function(c){return'<a class="chip" data-c="'+esc(c.name)+'" title="'+esc(c.desc)+'">'+esc(c.name)+" "+c.n+"</a>"}).join("")+'</p><p class="mu">按节目浏览（点演员打开全文）：</p>';
M.shows.filter(function(s){return!fs.value||fs.value===s.id}).forEach(function(s){h+="<details"+(fs.value===s.id?" open":"")+"><summary><b>"+esc(s.name)+"</b></summary>";s.seasons.filter(function(z){return!fz.value||fz.value===z.id}).forEach(function(z){var first=z.episodes[0],seasonVideo=first&&VIDEOS[first.id]&&VIDEOS[first.id].seasonUrl;h+="<details"+(fz.value===z.id?" open":"")+"><summary>"+z.label+(z.tagged?' <span class="mu">有主题标签</span>':"")+(seasonVideo?' <a class="season-video" href="'+esc(seasonVideo)+'" target="_blank" rel="noopener noreferrer">官方季页 ↗</a>':"")+"</summary>";z.episodes.forEach(function(e){h+='<details><summary>第'+e.episode+'期 <span class="mu">'+e.acts.length+' 场</span></summary>'+videoAnchors(e.id)+'<div class="acts">';e.acts.forEach(function(a){h+='<a data-a="'+a.id+'" title="'+esc(a.topic)+'">'+esc(a.performer)+"</a>"});h+="</div></details>"});h+="</details>"});h+="</details>"});o.innerHTML=h}
/* ---------- 阅读页：节目 / 季 / 期 / 演员链接 ---------- */
var ACTP={};PE.forEach(function(x){x.a.forEach(function(id){(ACTP[id]=ACTP[id]||[]).push(x.n)})});
function hashLink(k,v,label){return'<a class="rl" href="#'+k+"="+encodeURIComponent(v)+'">'+esc(label)+"</a>"}
function performerLinks(a){var names=(ACTP[a.id]||[]).filter(function(n,_,all){return n.indexOf("（")>=0||!all.some(function(o){return o!==n&&n.indexOf(o)>=0})});
if(!names.length)return esc(a.performer);if(names.length===1)return hashLink("p",names[0],a.performer);return names.map(function(n){return hashLink("p",n,n)}).join("、")}
/* d=节目 id 看全部季，d=季 id 看全部期，d=期 id 看该期全部场次 */
function dirView(d){var part=d.split("-"),s=M.shows.filter(function(x){return x.id===part[0]})[0],z=s&&part[1]&&SEAS[part[0]+"-"+part[1]],e=z&&part[2]&&z.season.episodes.filter(function(x){return x.id===d})[0];
$("stat").textContent="";if(!s||(part[1]&&!z)||(part[2]&&!e)){$("out").innerHTML='<p class="mu">没有找到这个节目、季或期。</p>';return}
var crumbs=[],title=s.name,items;
if(z){crumbs.push(hashLink("d",s.id,s.name));title+=" "+z.season.label}
if(e){crumbs.push(hashLink("d",z.season.id,z.season.label));title+=" 第"+e.episode+"期"}
if(e)items=e.acts.map(function(a){return hashLink("a",a.id,a.performer+"："+a.topic)});
else if(z)items=z.season.episodes.map(function(x){return hashLink("d",x.id,"第"+x.episode+"期")+' <span class="mu">'+x.acts.length+" 场</span>"});
else items=s.seasons.map(function(x){return hashLink("d",x.id,x.label)+' <span class="mu">'+x.episodes.length+" 期</span>"});
$("out").innerHTML=(crumbs.length?'<div class="nav">'+crumbs.join("<span>›</span>")+"</div>":"")+'<h2 class="rt">'+esc(title)+'</h2><ul class="dir">'+items.map(function(x){return"<li>"+x+"</li>"}).join("")+"</ul>"+(e?videoAnchors(e.id):"");scrollTo(0,0)}
function epId(aid){return aid.replace(/-p\d+$/,"")}
function loadEp(eid){if(window.__EP&&window.__EP[eid])return Promise.resolve(window.__EP[eid]);return load("data/js/episodes/"+eid+".js").then(function(){return window.__EP[eid]})}
function reader(aid,bn,q){var a=ACT[aid];if(!a){return}var t0=performance.now();$("stat").textContent="加载全文…";
return loadEp(epId(aid)).then(function(ep){var act=ep.acts.filter(function(x){return x.id===aid})[0],re=hlRe(terms(q||""),true);
var sib=a.epo.acts,i=a.idx,nav='<div class="nav"><a id="bk">← 返回</a>'+(i>0?'<a data-a="'+sib[i-1].id+'">← 上一场</a>':"")+(i<sib.length-1?'<a data-a="'+sib[i+1].id+'">下一场 →</a>':"")+'</div>';
var tagged=act.bits.some(function(b){return b.cats&&b.cats.length});
var h=nav+'<h2 class="rt">'+performerLinks(a)+"："+esc(act.topic)+'</h2><div class="rmeta">'+hashLink("d",a.show.id,a.show.name)+" · "+hashLink("d",a.sea.id,"第"+a.sea.season+"季")+" · "+hashLink("d",a.epo.id,"第"+a.epo.episode+"期")+" · 第"+act.chang+'场</div><div id="rd">';
act.bits.forEach(function(b){h+='<div id="'+b.id+'" class="bit">'+b.text.split("\n").map(function(line){return'<div class="line">'+mark(line,re)+'</div>'}).join("")+"</div>"});
h+="</div>";
var episodeVideos=VIDEOS[epId(aid)],actVideo=episodeVideos&&episodeVideos.acts&&episodeVideos.acts[aid];if(episodeVideos){var originalLinks=episodeVideos.official||[];h+='<div class="timebox" aria-label="本期原片入口"><b>本期原片 · '+esc(a.show.name)+' 第'+a.sea.season+'季 第'+a.epo.episode+'期</b>'+originalLinks.map(function(v){var suffix=v.part&&v.part!=="—"?" · "+v.part:"";return'<a href="'+esc(v.url)+'" target="_blank" rel="noopener noreferrer">'+esc(v.platform||"原片")+esc(suffix)+' ↗</a>'}).join("");if(actVideo&&actVideo.official){h+=actVideo.official.map(function(v){var suffix=v.part&&v.part!=="—"?" · "+v.part:"";return'<a href="'+esc(v.url)+'" target="_blank" rel="noopener noreferrer">'+esc(v.platform||"原片")+" · "+esc(v.title||"单场补充入口")+esc(suffix)+' ↗</a>'}).join("")}if(actVideo&&actVideo.url){var sec=actVideo.start||0,mm=String(Math.floor(sec/60)).padStart(2,"0"),ss=String(sec%60).padStart(2,"0"),url=actVideo.url+(actVideo.url.indexOf("?")>=0?"&":"?")+"t="+sec+"s";h+='<a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">YouTube 对照时点 · '+mm+':'+ss+' ↗</a>'}h+='</div>'}
var timepoints=(window.__TIMEPOINTS&&window.__TIMEPOINTS[act.id])||[];if(timepoints.length){h+='<div class="timebox" aria-label="本场已核实的视频时点"><b>视频时点 · 独立资料区</b>'+timepoints.map(function(t){return'<a href="'+esc(t.href)+'" target="_blank" rel="noopener noreferrer">'+esc(t.label)+' ↗</a>'+(t.note?'<span class="mu">'+esc(t.note)+'</span>':'')}).join("")+'</div>'}
if(tagged){var kw=function(k){return'<span class="kw">#'+esc(k)+"</span>"},more=act.kwsMore||[];
h+='<details class="tgbox"><summary>本场主题与标签</summary><div><b>本场主要主题</b>　'+act.themes.map(function(c){return'<a class="chip" data-c="'+esc(c)+'">'+esc(c)+"</a>"}).join("")+'</div><div style="margin-top:6px"><b>代表标签</b>　'+(act.kws||[]).map(kw).join("")+(more.length?'<details style="display:inline-block;vertical-align:top;margin-left:6px"><summary>其余 '+more.length+' 个标签</summary>'+more.map(kw).join("")+'</details>':"")+'</div></details>'}
h+='<div class="mu">'+act.bitCount+" 个段子 · "+act.chars+" 字 · "+act.id+"</div>";
$("out").innerHTML=h;$("stat").textContent=act.title+"（全文加载 "+(performance.now()-t0).toFixed(0)+" ms）";
var el=bn&&$(aid+"-b"+(bn<10?"0":"")+bn);if(el){el.scrollIntoView({block:"center"});Array.prototype.forEach.call(el.children,function(p){p.className="hit"})}else scrollTo(0,0);
$("bk").onclick=function(){if(window.__COMEDY_GLOBAL_QUERY){var q=window.__COMEDY_GLOBAL_QUERY;window.__COMEDY_GLOBAL_QUERY="";setHash({q:q})}else history.back()}})}
function sync(){$("timing").textContent=JSON.stringify(T);window.__T=T}
function setHash(o){var s=[];["q","p","c","s","z","d","a","b"].forEach(function(k){if(o[k]&&String(o[k]).trim())s.push(k+"="+encodeURIComponent(o[k]))});var h="#"+s.join("&");if(h===location.hash||(h==="#"&&!location.hash))route();else location.hash=h}
function parse(){var raw=location.hash.slice(1);if(raw.indexOf("global-act-")===0){var q=sessionStorage.getItem("comedy-global-search-query")||"";sessionStorage.removeItem("comedy-global-search-query");window.__COMEDY_GLOBAL_QUERY=q;return{q:q,a:raw.slice("global-act-".length)}}var o={};raw.split("&").forEach(function(p){var i=p.indexOf("=");if(i>0)o[p.slice(0,i)]=decodeURIComponent(p.slice(i+1))});return o}
function route(){var o=parse();$("q").value=o.q||"";$("p").value=o.p||"";cs.value=o.c||"";fs.value=o.s||"";fillSeasons();fz.value=o.z||"";root.dataset.reading=o.a||o.d?"true":"false";$("searchpanel").open=!(o.a||o.d);$("filters").open=!!(o.p||o.c||o.s||o.z);if(o.a)reader(o.a,+o.b||0,o.q);else if(o.d)dirView(o.d);else run().then(function(){var y=sessionStorage.getItem("comedy-reader-return-scroll");if(y!==null){sessionStorage.removeItem("comedy-reader-return-scroll");history.scrollRestoration="manual";setTimeout(function(){requestAnimationFrame(function(){scrollTo(0,+y)})},100)}})}
window.addEventListener("hashchange",route);$("go").onclick=go;$("clr").onclick=function(){location.hash=""; if(!location.hash)route()};
["q","p"].forEach(function(i){$(i).addEventListener("keydown",function(e){if(e.key==="Enter")go()})});
route();T.loadMs=Math.round(performance.now()-T0);sync();
return function(){window.removeEventListener("hashchange",route)};
};
