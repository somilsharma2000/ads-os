// Button harness: runs the real dashboard JS with a DOM stub and
// exercises every main button. Run: node tests/dashboard_harness.js
const fs=require("fs"),vm=require("vm"),path=require("path");
const html=fs.readFileSync(path.join(__dirname,"..","index.html"),"utf8");
const js=html.match(/<script>\n([\s\S]*)\n<\/script>/)[1];
function el(id){return{id,value:"",textContent:"",innerHTML:"",hidden:false,disabled:false,open:false,
 style:{},dataset:{},classList:{add(){},remove(){},toggle(){}},
 setAttribute(){},removeAttribute(){},addEventListener(){},focus(){this.focused=true},click(){}}}
const els={};const get=id=>els[id]||(els[id]=el(id));
get("cap").value="5000";get("spend").value="0";
["lservice","lprice","larea","ltime"].forEach(id=>get(id).value="unknown");
get("lbooked").value="no";get("lmoney").value="0";get("ktarget").value="300";
const tabs=["home","leads","approvals","reports","more","integrations"].map(v=>{const t=el("tab-"+v);t.dataset.view=v;return t});
const views=["home","leads","approvals","reports","more","integrations"].map(v=>el("view-"+v));
const store={};
const ctx={console,setTimeout,clearTimeout,AbortController,URL,Blob:class{},
 document:{getElementById:get,activeElement:null,createElement:()=>el("a"),
  querySelectorAll:sel=>sel==="nav button"?tabs:views,
  querySelector:sel=>tabs.find(t=>sel.includes(t.dataset.view))||null},
 localStorage:{getItem:k=>store[k]||null,setItem:(k,v)=>store[k]=v},
 sessionStorage:{getItem:()=>null,setItem(){},removeItem(){}},
 matchMedia:()=>({matches:true}),confirm:()=>true,prompt:()=>"₹1,499",
 fetch:async()=>{throw new Error("offline")}};
ctx.window={scrollTo(){},addEventListener(){}};
vm.createContext(ctx);
vm.runInContext(js+`
;globalThis.__t={get S(){return S},addLead,toggleBooked,saveBudget,render,leadPhone,addApproval,decide,checkNegatives,killCheck,addCompetitor};`,ctx);
const t=ctx.__t,$=get;let pass=0,fail=0;
const ok=(name,cond)=>{cond?pass++:fail++;console.log((cond?"PASS":"FAIL")+" "+name)};
ok("empty state has no duplicate Add lead button",!$("leadlist").innerHTML.includes("Add lead"));
ok("action list opens leads",$("actions").innerHTML.includes("No leads today")&&$("actions").innerHTML.includes("Open leads"));
$("lname").value="Test Customer";$("lphone").value="09876543210";
["lservice","lprice","larea","ltime"].forEach(id=>$(id).value="yes");
t.addLead();
ok("lead added",t.S.leads.length===1);
ok("call link from 0-prefix number",$("leadlist").innerHTML.includes("tel:+919876543210"));
ok("whatsapp link",$("leadlist").innerHTML.includes("https://wa.me/919876543210"));
ok("hot action shown",$("actions").innerHTML.includes("hot lead"));
$("leadsearch").value="zzz";t.render();
ok("search no match",$("leadlist").innerHTML.includes("No lead matches"));
$("leadsearch").value="test";t.render();
ok("search match",$("leadlist").innerHTML.includes("Test Customer"));
$("leadsearch").value="";
t.toggleBooked(0); // prompt stub returns ₹1,499
ok("booked, amount parsed",t.S.leads[0].booked===true&&t.S.leads[0].money===1499);
ok("kpi bookings=1",String($("k-book").textContent)==="1");
$("spend").value="4600";$("cap").value="5000";t.saveBudget();
ok("budget saved",t.S.spend===4600);
ok("bar red at 92%",$("budgetbar").className==="stop");
$("spend").value="1000";t.saveBudget();
ok("bar green at 20%",$("budgetbar").className==="okbar");
ok("cost per booking",String($("k-cpb").textContent).includes("1,000"));
$("aprop").value="Pause keyword X";t.addApproval();
ok("approval pending + action",t.S.approvals[0].status==="PENDING"&&$("actions").innerHTML.includes("approval"));
t.decide(0,"APPROVED");ok("approved",t.S.approvals[0].status==="APPROVED");
$("negterms").value="job\nspa price";t.checkNegatives();
ok("negative check",$("negmsg").innerHTML.includes("OK: job")&&$("negmsg").innerHTML.includes("Block: spa price"));
$("kspend").value="2000";$("kqual").value="0";$("kclicks").value="40";t.killCheck();
ok("kill check",$("killmsg").innerHTML.includes("Pause and review"));
$("cname").value="Rival Spa";$("cprice").value="999";$("crating").value="4.5";$("creviews").value="10";t.addCompetitor();
ok("competitor saved",!!t.S.competitors["Rival Spa"]);
ok("leadPhone invalid",t.leadPhone({phone:"123"})==="");
ok("leadPhone 0091",t.leadPhone({phone:"00919876543210"})==="9876543210");
ok("data persisted",!!store["adsos-v1"]);
console.log(`\n${pass} PASS, ${fail} FAIL`);
process.exit(fail?1:0);
