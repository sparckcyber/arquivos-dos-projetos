import base64, json, re, struct, subprocess, tempfile
from pathlib import Path
from PIL import Image
root=Path(".")
html_path=root/"mapa-forja-lobby-com-terreno (1).html"
s=html_path.read_text(encoding="utf-8")
parts=sorted((root/"assets").glob("personagem-branco-*.b64"))
if not parts: raise SystemExit("Partes do modelo não encontradas")
model=base64.b64decode("".join(p.read_text(encoding="utf-8") for p in parts))
off=12; chunks=[]
while off<len(model):
    n,typ=struct.unpack_from("<I4s",model,off)
    chunks.append((typ,model[off+8:off+8+n]))
    off+=8+n
j=json.loads(next(d for t,d in chunks if t==b"JSON"))
bin0=next(d for t,d in chunks if t==b"BIN\0")
view_id=j["images"][0]["bufferView"]; view=j["bufferViews"][view_id]
img_start=view["byteOffset"]; old_len=view["byteLength"]
im=Image.open(__import__("io").BytesIO(bin0[img_start:img_start+old_len])).convert("RGB")
im=im.resize((1024,1024),Image.Resampling.LANCZOS)
buf=__import__("io").BytesIO(); im.save(buf,format="JPEG",quality=88,optimize=True,progressive=True)
new_img=buf.getvalue(); new_bin=bin0[:img_start]+new_img+bin0[img_start+old_len:]
delta=len(new_img)-old_len; view["byteLength"]=len(new_img)
for i,v in enumerate(j["bufferViews"]):
    if i!=view_id and v.get("byteOffset",0)>img_start: v["byteOffset"]+=delta
j["buffers"][0]["byteLength"]=len(new_bin)
jb=json.dumps(j,separators=(",",":")).encode("utf-8"); jb+=b" "*((4-len(jb)%4)%4)
new_bin+=b"\0"*((4-len(new_bin)%4)%4)
glb=bytearray(b"glTF"+struct.pack("<II",2,12+8+len(jb)+8+len(new_bin)))
glb+=struct.pack("<I4s",len(jb),b"JSON")+jb
glb+=struct.pack("<I4s",len(new_bin),b"BIN\0")+new_bin
model64=base64.b64encode(glb).decode("ascii")
note=("13) Personagem alternativo de camiseta branca e jeans integrado ao lobby e ao jogo: GLB rigado com animações Idle/Walk/Run/Jump; seleção no menu Personagens, persistida em localStorage. O personagem original continua disponível. Esquema v2, lobby e Terrenov2 preservados. O modelo foi otimizado para celular e incorporado ao HTML. Os sete FBX recentes foram identificados como MotionOnlyScene (clipes sem malha de personagem); a conversão/retargetização para os rigs do projeto permanece pendente. Testes: sintaxe dos scripts e integridade dos dados; teste visual/controles em Android pendente.\n")
if "13) Personagem alternativo" not in s:
    s=s.replace("-->\n<html lang=\"pt-BR\">",note+"-->\n<html lang=\"pt-BR\">")
s=s.replace("@media(max-width:650px){#lobbyMarca",
"#lobbyCharacterOptions{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}#lobbyCharacterOptions button{flex:1 1 145px;min-height:48px;background:#263b50;color:#fff;border:1px solid #ffffff55;border-radius:9px;padding:10px;font-weight:700}#lobbyCharacterOptions button.selected{border-color:#ffc43b;background:#6c4a16}\n@media(max-width:650px){#lobbyMarca")
anchor="</script>\n<script>\n(()=>{\n const root=document.getElementById('lobbyForja')"
if anchor not in s: raise SystemExit("Ponto de inserção do modelo não encontrado")
s=s.replace(anchor,"</script>\n<script>window.MAPA_FORJA_PERSONAGEM_BRANCO_GLTF=\""+model64+"\";</script>\n<script>\n(()=>{\n const root=document.getElementById('lobbyForja')",1)
ls=s.index(" function loadHero(){"); le=s.index("\n loadHero();let last=0;",ls)
lobby=""" function clearLobbyModel(){if(mixer){mixer.stopAllAction();mixer=null;}holder.clear();active=null;weapon=null;ready=false;holder.position.set(0,0,0);holder.rotation.set(0,0,0);holder.scale.set(1,1,1);}
 function fitLobbyModel(){const box=new THREE.Box3().setFromObject(holder),size=box.getSize(new THREE.Vector3());holder.scale.setScalar(2.65/(size.y||2.65));holder.updateMatrixWorld(true);const grounded=new THREE.Box3().setFromObject(holder);holder.position.y-=grounded.min.y;holder.position.x=.85;holder.position.z=.1;holder.updateMatrixWorld(true);ready=true;}
 function loadWhiteLobby(){try{const bin=atob(window.MAPA_FORJA_PERSONAGEM_BRANCO_GLTF),bytes=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)bytes[i]=bin.charCodeAt(i);new THREE.GLTFLoader().parse(bytes.buffer,'',gltf=>{const model=gltf.scene||gltf.scenes[0];model.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;o.frustumCulled=false;}});holder.add(model);mixer=new THREE.AnimationMixer(model);const idle=(gltf.animations||[]).find(c=>/idle/i.test(c.name))||(gltf.animations||[])[0];if(idle){active=mixer.clipAction(idle);active.play();}fitLobbyModel();},e=>{console.error('Personagem branco não carregado',e);loadHero('original');});}catch(e){console.error('Falha ao abrir personagem branco',e);loadHero('original');}}
 function loadHero(type){const chosen=type||localStorage.getItem('mapaForjaPersonagem')||'original';localStorage.setItem('mapaForjaPersonagem',chosen);clearLobbyModel();if(chosen==='branco'){loadWhiteLobby();return;}if(!window.HEROI?.fbx)return;try{const bin=atob(HEROI.fbx),bytes=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)bytes[i]=bin.charCodeAt(i);const model=new THREE.FBXLoader().parse(bytes.buffer,'');model.scale.setScalar(.009);model.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;o.frustumCulled=false;const mats=Array.isArray(o.material)?o.material:[o.material];for(const mat of mats){if(!mat)continue;mat.transparent=false;mat.opacity=1;mat.depthWrite=true;mat.alphaTest=mat.map?.format===THREE.RGBAFormat?.18:0;mat.side=THREE.DoubleSide;mat.needsUpdate=true;}}});holder.add(model);mixer=new THREE.AnimationMixer(model);play(HEROI.anims.r_parado?'r_parado':'parado');const hand=model.getObjectByName('mixamorigRightHand')||model.getObjectByName('mixamorigRightHandIndex1');const gun64=HEROI.armas&&HEROI.armas[0];if(hand&&gun64){const b=atob(gun64),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);new THREE.GLTFLoader().parse(u.buffer,'',g=>{weapon=g.scene;weapon.scale.setScalar(.75);weapon.rotation.set(0,Math.PI/2,0);weapon.position.set(.02,.02,.02);hand.add(weapon);},e=>console.warn('Arma do lobby não carregada',e));}fitLobbyModel();}catch(e){console.error('Lobby: falha ao carregar herói',e)}}
"""
s=s[:ls]+lobby+s[le:]
old_choice=" document.getElementById('lobbyPersonagens').onclick=()=>{title.textContent='PERSONAGENS';txt.textContent='Sobrevivente equipado. A seleção de outros personagens será liberada quando houver modelos adicionais cadastrados no projeto.';modal.style.display='flex'};"
new_choice=""" document.getElementById('lobbyPersonagens').onclick=()=>{title.textContent='PERSONAGENS';txt.textContent='Escolha quem vai entrar no mapa. A seleção também será usada durante a partida.';let opts=document.getElementById('lobbyCharacterOptions');if(!opts){opts=document.createElement('div');opts.id='lobbyCharacterOptions';txt.after(opts);}opts.innerHTML='';[['original','Sobrevivente original'],['branco','Novo sobrevivente · camiseta branca']].forEach(([id,label])=>{const b=document.createElement('button');b.textContent=label;b.className=(localStorage.getItem('mapaForjaPersonagem')||'original')===id?'selected':'';b.onclick=()=>{loadHero(id);[...opts.children].forEach(x=>x.classList.remove('selected'));b.classList.add('selected');modal.style.display='none';};opts.appendChild(b);});modal.style.display='flex'};"""
if old_choice not in s: raise SystemExit("Botão Personagens não encontrado")
s=s.replace(old_choice,new_choice,1)
ms=s.index("if(window.HEROI)try{",s.index("/* HERÓI em 3a pessoa"))
ae=s.index("function animar(n)",ms)
main="""if(window.HEROI)try{
 function clipe(m,nome,c,quadril){const tr=[];for(const[b,q]of Object.entries(c.r)){const o=m.getObjectByName('mixamorig'+b);if(!o)continue;const v=[],x=new THREE.Quaternion();for(const k of q){x.set(k[1],k[2],k[3],k[4]);if(c.rel[b])x.premultiply(o.quaternion);v.push(...x.toArray())}tr.push(new THREE.QuaternionKeyframeTrack(o.name+'.quaternion',q.map(k=>k[0]/c.fps),v))}const h=m.getObjectByName('mixamorigHips');if(h&&c.h.length)tr.push(new THREE.VectorKeyframeTrack(h.name+'.position',c.h.map(k=>k[0]/c.fps),c.h.flatMap(k=>[h.position.x,k[2]*100*quadril/96.37,h.position.z])));return new THREE.AnimationClip(nome,c.n/c.fps,tr)}
 if(localStorage.getItem('mapaForjaPersonagem')==='branco'&&window.MAPA_FORJA_PERSONAGEM_BRANCO_GLTF){const raw=atob(window.MAPA_FORJA_PERSONAGEM_BRANCO_GLTF),bytes=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);new THREE.GLTFLoader().parse(bytes.buffer,'',gltf=>{const model=gltf.scene||gltf.scenes[0];model.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;o.frustumCulled=false;}});const bounds=new THREE.Box3().setFromObject(model),size=bounds.getSize(new THREE.Vector3());model.scale.setScalar(1.65/(size.y||1));model.updateMatrixWorld(true);const grounded=new THREE.Box3().setFromObject(model);model.position.y-=grounded.min.y;heroi.add(model);mixer=new THREE.AnimationMixer(model);const clips=gltf.animations||[];const find=n=>clips.find(c=>new RegExp(n,'i').test(c.name));const idle=find('idle')||clips[0],walk=find('walk')||idle,run=find('run')||walk,jump=find('jump')||idle;const action=c=>c?mixer.clipAction(c):null;acoes.r_parado=action(idle);acoes.parado=acoes.r_parado;acoes.r_andar=action(walk);acoes.andar=acoes.r_andar;acoes.r_correr=action(run);acoes.correr=acoes.r_correr;acoes.r_dir=acoes.r_andar;acoes.r_esq=acoes.r_andar;acoes.r_tiro=acoes.r_parado;acoes.r_rajada=acoes.r_parado;acoes.r_mira=acoes.r_parado;acoes.pular=action(jump);acoes.r_pular=acoes.pular;montar();},e=>console.error('Falha ao carregar personagem branco na partida',e));}
 else{const bin=atob(HEROI.fbx),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);const m=new THREE.FBXLoader().parse(u.buffer,'');m.scale.setScalar(.009);const quadril=m.getObjectByName('mixamorigHips').position.y;m.traverse(c=>{if(c.isMesh){c.castShadow=true;c.frustumCulled=false}});heroi.add(m);mixer=new THREE.AnimationMixer(m);for(const[nome,c]of Object.entries(HEROI.anims))acoes[nome]=mixer.clipAction(clipe(m,nome,c,quadril));montar();}
 if(HEROI.zumbi){const b=atob(HEROI.zumbi),w=new Uint8Array(b.length);for(let i=0;i<b.length;i++)w[i]=b.charCodeAt(i);zumbi=new THREE.FBXLoader().parse(w.buffer,'');const alt=new THREE.Box3().setFromObject(zumbi).getSize(new THREE.Vector3()).y;zumbi.scale.setScalar(1.65/alt);const q=zumbi.getObjectByName('mixamorigHips').position.y;for(const[nome,c]of Object.entries(HEROI.anims))zclipes[nome]=clipe(zumbi,nome,c,q);montar();}
}catch(e){console.error(e);alert_('Não consegui carregar o personagem.')}
"""
s=s[:ms]+main+s[ae:]
html_path.write_text(s,encoding="utf-8")
for p in parts:p.unlink()
for p in [root/"scripts/forja-personagem.py",root/".github/workflows/forja-personagem.yml"]:
    if p.exists(): p.unlink()
clean=re.sub(r"<!--[\s\S]*?-->","",s)
scripts=re.findall(r"<script\b[^>]*>([\s\S]*?)</script>",clean,re.I)
for code in (x for x in scripts if x.strip()):
    with tempfile.NamedTemporaryFile("w",suffix=".js",delete=False,encoding="utf-8") as f:
        f.write(code); name=f.name
    subprocess.run(["node","--check",name],check=True); Path(name).unlink()
if "window.MAPA_FORJA_TERRAIN_GLTF='" not in s or "window.HEROI={fbx:" not in s or "window.MAPA_FORJA_PERSONAGEM_BRANCO_GLTF=" not in s:
    raise SystemExit("Integridade dos modelos não passou")
if len(glb)>3000000: raise SystemExit("O GLB otimizado ficou grande demais")
html_path.write_text(s,encoding="utf-8")
print("OK: modelo otimizado",len(glb),"bytes; HTML",html_path.stat().st_size,"bytes; scripts",len([x for x in scripts if x.strip()]))
