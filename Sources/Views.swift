import SwiftUI

struct AnimatedMoney: View, Animatable {
 var amount:Double
 var animatableData:Double { get { amount } set { amount=newValue } }
 var body:some View { Text(money(amount,0)).monospacedDigit() }
}
struct ContentView: View {
 @ObservedObject var m:Model
 var body:some View {
  VStack(spacing:0) {
   HStack { Text("fabiq").font(.system(size:27,weight:.bold,design:.rounded));Text("Design intelligence").foregroundStyle(muted);Text("Synthetic pricing").font(.system(size:9)).foregroundStyle(muted);Spacer();Label(m.connected ? "Fusion connected":"Fusion offline",systemImage:"circle.fill").font(.system(size:11)).foregroundStyle(m.connected ? positive:muted) }.padding(16).background(.white)
   Divider()
   VStack(alignment:.leading,spacing:11) {
    if m.tab != "Preview" { header }
    documentLink
    metrics
    if m.stagedFlow && m.tab != "Preview" { stageBar }
    tabs
   }.padding(16)
   Divider()
   ScrollViewReader { proxy in
    ScrollView {
     VStack(alignment:.leading,spacing:18) {
      if m.tab == "Opportunities" {
       assembly
       if m.available.isEmpty { enclosureReady.id("review") } else { HStack(alignment:.top,spacing:16) { cards;detail }.id("review") }
      } else if m.tab == "Preview" { explodedPreview.id("review") } else if m.tab == "Portfolio" { portfolio.id("review") }
      else if m.tab == "BOM & spend" { bom.id("review") }
      else { VStack(alignment:.leading,spacing:12) { Text("Change history").font(.title2);ForEach(Array(m.activity.enumerated()),id:\.offset) { _,a in Text(a) } }.padding(20).card() }
      Label(m.message,systemImage:m.busy ? "clock":"checkmark.circle").font(.system(size:11)).foregroundStyle(muted).textSelection(.enabled)
     }.padding(22)
    }.onChange(of:m.selected) { _,_ in withAnimation(.easeInOut(duration:0.3)) { proxy.scrollTo("review",anchor:.top) } }
     .onChange(of:m.tab) { _,_ in withAnimation(.easeInOut(duration:0.3)) { proxy.scrollTo("review",anchor:.top) } }
   }
  }.frame(minWidth:780,minHeight:760).background(base).foregroundStyle(ink).preferredColorScheme(.light).tint(ink)
   .sheet(isPresented:$m.why) { whySheet.frame(width:820,height:740) }
   .sheet(isPresented:$m.showFamily) { familySheet.frame(width:780,height:480) }

 }
 var header:some View {
  HStack {
   VStack(alignment:.leading,spacing:6) { Text("OPEN RACK V3 · POWER SYSTEMS").font(.system(size:10,weight:.semibold)).foregroundStyle(muted);Text("3 kW power supply").font(.system(size:29,weight:.semibold));Text("Open Rack V3  /  New design  /  Past BOM intelligence").font(.system(size:12)).foregroundStyle(muted) }
   Spacer()
   VStack(alignment:.trailing,spacing:8) {
    Button("Undo last approval",action:m.undo).disabled(m.busy || !m.canApply || m.currentDocument?.applied.isEmpty != false)
    Button("Reset changes",action:m.reset).disabled(m.busy || !m.canApply)
   }.font(.system(size:11))
  }
 }
 var documentLink:some View {
  HStack(spacing:12) {
   Image(systemName:"link").foregroundStyle(positive)
   VStack(alignment:.leading,spacing:5) { Text(m.currentDocument?.name ?? "Open a Fusion design").font(.system(size:12,weight:.semibold));Text(m.canApply ? "Linked · engineering changes apply to this document":"Select a document to coordinate with Fusion").font(.system(size:10)).foregroundStyle(m.canApply ? positive:muted) }
   Spacer()
   Picker("Fusion document",selection:$m.documentID) { if m.documents.isEmpty { Text("No open designs").tag("") };ForEach(m.documents) { d in Text(d.name+(d.supported ? "":" · unmapped")).tag(d.id) } }.labelsHidden().frame(width:230).disabled(m.busy)
   Button(m.canApply ? "Linked":"Link") { m.send("link") }.disabled(m.busy || m.canApply || m.currentDocument?.supported != true)
   Button("Use active",action:m.useActive).disabled(m.busy || !m.connected)
   Toggle("Follow active",isOn:$m.followActive).toggleStyle(.switch).controlSize(.mini).font(.system(size:10))
  }.padding(14).card()
 }
 var metrics:some View {
  HStack(spacing:12) {
   metric("COST PER ASSEMBLY",money(160.76-m.savings),"Mechanical build · synthetic USD")
   metric("FAMILY ANNUAL OPPORTUNITY",money(m.annualOpportunity,0),"12,000 builds / year · synthetic USD")
   VStack(alignment:.leading,spacing:9) {
    Text("APPROVED SAVINGS / YEAR").font(.system(size:9,weight:.semibold)).foregroundStyle(muted)
    AnimatedMoney(amount:m.annualSavings).font(.system(size:28,weight:.semibold,design:.rounded)).foregroundStyle(purple).animation(.easeOut(duration:1),value:m.annualSavings)
    Button("\(opportunities.filter { m.applied($0.id) }.count) of 4 approved · view family impact") { m.showFamily=true }.buttonStyle(.plain).font(.system(size:10)).foregroundStyle(muted)
   }.frame(maxWidth:.infinity,alignment:.leading).padding(16).card()
  }
 }
 func metric(_ title:String,_ value:String,_ sub:String)->some View {
  VStack(alignment:.leading,spacing:9) { Text(title).font(.system(size:9,weight:.semibold)).foregroundStyle(muted);Text(value).font(.system(size:28,weight:.semibold,design:.rounded));Text(sub).font(.system(size:10)).foregroundStyle(muted).fixedSize(horizontal:false,vertical:true) }.frame(maxWidth:.infinity,alignment:.leading).padding(16).card()
 }
 var tabs:some View {
  HStack(spacing:10) { ForEach(["Opportunities","Preview","Portfolio","BOM & spend","Activity"],id:\.self) { t in Button(t) { withAnimation(.easeInOut(duration:0.25)) { m.tab=t } }.buttonStyle(.plain).font(.system(size:12,weight:m.tab == t ? .bold:.regular)).padding(10).background(m.tab == t ? .white:.clear).clipShape(RoundedRectangle(cornerRadius:7)) };Spacer();Menu("CAD workspace") { Button("Open original PSU STEP") { m.send("import_psu") };Button("Export reviewed STEP") { m.send("export") };Toggle("Legacy one-shot review",isOn:Binding(get:{ !m.stagedFlow },set:{ m.setStagedFlow(!$0) }));Toggle("Recording controls",isOn:$m.recording);if m.recording { Button("Reset demo",action:m.reset).keyboardShortcut("0",modifiers:[.command,.shift]) } }.fixedSize().disabled(m.busy) }
 }
 var assembly:some View {
  VStack(spacing:0) {
   HStack { Label("LIVE ENGINEERING SNAPSHOT",systemImage:"cube.transparent").font(.system(size:10,weight:.semibold));Spacer();Button("Show in Fusion") { m.send("focus") }.disabled(m.busy || !m.canApply);if !m.exportPath.isEmpty { Button("Reveal STEP",action:m.revealExport) } }.font(.system(size:10)).padding(12)
   if let image=m.previewImage { Image(nsImage:image).resizable().aspectRatio(contentMode:.fit).frame(maxWidth:.infinity).frame(height:m.stagedFlow ? 130:180).background(Color(red:0.16,green:0.19,blue:0.24)) }
  }.card()
 }
 var cards:some View {
  VStack(spacing:10) { ForEach(m.available) { o in
   Button { m.selected=o.id } label: {
    VStack(alignment:.leading,spacing:8) {
     HStack { Text(o.category).font(.system(size:8,weight:.bold));Spacer();if m.applied(o.id) { Image(systemName:"checkmark.circle.fill").foregroundStyle(positive) } }
     Text(o.title).font(.system(size:13,weight:.semibold)).multilineTextAlignment(.leading)
     Text(o.subtitle).font(.system(size:10)).foregroundStyle(muted).multilineTextAlignment(.leading)
     Text(o.partInfo.name).font(.system(size:11,weight:.medium));Text(o.partInfo.number).font(.system(size:9,design:.monospaced)).foregroundStyle(muted)
     Text("\(money(m.saving(o))) / unit · \(money(m.saving(o)*Double(family.volume),0)) / year").font(.system(size:11,weight:.semibold)).foregroundStyle(positive)
     evidence(o,compact:true)
    }.padding(13).frame(maxWidth:.infinity,alignment:.leading).background(m.selected == o.id ? Color(red:0.94,green:0.95,blue:0.98):.white).clipShape(RoundedRectangle(cornerRadius:12)).overlay(RoundedRectangle(cornerRadius:12).stroke(m.selected == o.id ? ink:line,lineWidth:1))
   }.buttonStyle(.plain)
  } }.frame(width:220)
 }
 func evidence(_ o:Opportunity,compact:Bool=false)->some View {
  VStack(alignment:.leading,spacing:5) {
   Text("\(family.units(o.id).formatted()) bought · \(o.partInfo.approved.count) approved suppliers").fontWeight(.medium)
   Text("Plant prices \(family.priceRange(o.id))")
   Text("Where used: 3 kW PSU · 5.5 kW PSU · BBU")
   HStack { Text("\(o.partInfo.confidence)% match").fontWeight(.semibold).padding(.horizontal,6).padding(.vertical,3).background(positive.opacity(0.08)).clipShape(Capsule());if !compact { Text("Last 12 months · Texas / Mexico / Malaysia") } }.foregroundStyle(positive)
  }.font(.system(size:compact ? 9:11)).foregroundStyle(muted).fixedSize(horizontal:false,vertical:true)
 }
 var detail:some View {
  VStack(alignment:.leading,spacing:14) {
   pastBOM(m.current)
   Text("RECOMMENDED CHANGE").font(.system(size:9,weight:.semibold)).foregroundStyle(muted)
   Text(m.current.title).font(.system(size:22,weight:.semibold))
   Text(m.current.subtitle).font(.system(size:12)).foregroundStyle(positive)
   Text(m.current.partInfo.name).font(.system(size:13,weight:.medium));Text(m.current.partInfo.number).font(.system(size:10,design:.monospaced)).foregroundStyle(muted)
   Text(m.current.reason).font(.system(size:12)).foregroundStyle(muted).fixedSize(horizontal:false,vertical:true)
   if m.selected == "fan" {
    HStack { Picker("Freight",selection:$m.fan.air) { Text("Sea freight").tag(false);Text("Air freight").tag(true) }.pickerStyle(.segmented).frame(maxWidth:300).disabled(m.applied("fan"));Text(m.fan.days<=35 ? "Meets 6 Dec build":"Misses 6 Dec build").font(.system(size:10,weight:.semibold)).foregroundStyle(m.fan.days<=35 ? positive:.orange) }
   }
   comparison
   Text("Also saves on 5.5 kW PSU and BBU · \(money(m.saving(m.current)*Double(family.volume),0)) family-wide per year").font(.system(size:11,weight:.semibold)).foregroundStyle(positive)
   if m.selected == "latch" { Text("$9.00 = $17.00 custom latch − $8.00 standard latch; one latch per assembly. No additional service savings are assumed.").font(.system(size:11)).foregroundStyle(muted) }
   DisclosureGroup("Why this part?") {
    evidence(m.current)
    Text(m.current.source).font(.system(size:11))
    if m.selected == "fan" { fanTradeoff }
    Button(m.thinking ? "Analyzing…":"Analyze with AI",action:m.analyze).font(.system(size:10)).disabled(m.thinking)
    if let note=m.aiNotes[m.selected] { Text(note).font(.system(size:11)).foregroundStyle(muted) }
   }.font(.system(size:12,weight:.semibold))
   if m.selected == "fan" { Text(m.fan.recommendation).font(.system(size:11)).foregroundStyle(muted).fixedSize(horizontal:false,vertical:true) }
   Text(m.current.caution).font(.system(size:10)).foregroundStyle(muted).fixedSize(horizontal:false,vertical:true).padding(10).background(base).clipShape(RoundedRectangle(cornerRadius:8))
   HStack { Button("Inspect in Fusion") { m.send("focus") }.disabled(!m.canApply || m.busy);Spacer();Button(m.applied(m.selected) ? "Approved": m.selected == "fan" ? "Approve sourcing plan":"Approve & edit CAD",action:m.approve).buttonStyle(.borderedProminent).tint(purple).disabled(!m.canApply || m.busy || m.applied(m.selected)) ;Button { m.selected=m.available.first?.id ?? "vent";m.message="Opportunity kept for later review." } label: { Image(systemName:"xmark") }.buttonStyle(.plain) }.font(.system(size:11))
  }.padding(16).frame(maxWidth:.infinity,alignment:.leading).card()
 }
 var comparison:some View {
  let o=m.current;let p=o.partInfo;let fan=o.id == "fan"
  return VStack(spacing:0) {
   compareRow("","CURRENT","PROPOSED",header:true)
   compareRow("Unit cost",money(p.price*Double(o.quantity)),money(fan ? m.fan.landed:p.proposed*Double(o.quantity)))
   compareRow("Lead time","\(p.lead) days","\(fan ? m.fan.days:o.proposedLead) days")
   compareRow("Approved suppliers","\(p.approved.count)",fan ? "1 · qualification pending":"\(p.approved.count)")
   compareRow("Where-used count","3 products","3 products")
   compareRow("Spares + warranty / unit","$1.95",fan ? "$1.95 + defects in landed cost":"$1.95 · unchanged")
   compareRow("Mass / part",String(format:"%.1f g",p.mass*1000),String(format:"%.1f g",o.proposedMass*1000))
   compareRow("Saving / assembly","—",money(m.saving(o)))
   compareRow("Saving / family year","—",money(m.saving(o)*Double(family.volume),0))
  }.background(base).clipShape(RoundedRectangle(cornerRadius:8))
 }
 func compareRow(_ label:String,_ current:String,_ proposed:String,header:Bool=false)->some View {
  HStack(alignment:.top,spacing:8) { Text(label).frame(maxWidth:.infinity,alignment:.leading);Text(current).frame(maxWidth:.infinity,alignment:.leading);Text(proposed).frame(maxWidth:.infinity,alignment:.leading) }.font(.system(size:header ? 9:11,weight:header ? .semibold:.regular)).padding(.horizontal,11).padding(.vertical,8).overlay(alignment:.bottom) { Divider() }
 }
 var portfolio:some View {
  VStack(alignment:.leading,spacing:18) {
   Text("One platform. Three products.").font(.system(size:24,weight:.semibold))
   Text("Mechanical enclosure + cooling scope · build, service spares and warranty").font(.system(size:11)).foregroundStyle(muted)
   HStack(alignment:.top,spacing:12) { ForEach(family.products) { p in
    VStack(alignment:.leading,spacing:10) { Text(p.name).font(.system(size:17,weight:.semibold));Text(money(p.trueCost-m.savings)).font(.system(size:27,weight:.semibold));Text("True cost / unit");Text("\(p.volume.formatted()) units / year");Text("\(money((p.trueCost-m.savings)*Double(p.volume),0)) annual spend").fontWeight(.semibold);Text("Build \(money(p.build-m.savings)) · spares \(money(p.spares)) · warranty \(money(p.warranty))").foregroundStyle(muted) }.font(.system(size:11)).frame(maxWidth:.infinity,alignment:.leading).padding(16).card()
   } }
   Text("Savings by lever · annual portfolio opportunity").font(.system(size:16,weight:.semibold))
   savingsWaterfall
   Text("Shared parts & where-used").font(.system(size:16,weight:.semibold))
   ForEach(family.parts) { p in HStack { VStack(alignment:.leading,spacing:3) { Text(p.name).fontWeight(.medium);Text(p.number).font(.system(size:10,design:.monospaced)).foregroundStyle(muted) };Spacer();Text("3 kW PSU   ·   5.5 kW PSU   ·   BBU") }.font(.system(size:12));Divider() }
  }.padding(20).card()
 }
 var savingsWaterfall:some View {
  let total=m.annualOpportunity
  var offset=0.0
  let rows=opportunities.map { o -> (String,Double,Double) in let value=m.saving(o)*Double(family.volume);defer { offset += value };return (o.category,value,offset) }
  return VStack(spacing:10) {
   ForEach(rows,id:\.0) { row in HStack { Text(row.0).font(.system(size:9,weight:.medium)).frame(width:135,alignment:.leading);GeometryReader { g in Rectangle().fill(positive.opacity(0.75)).frame(width:max(1,g.size.width*abs(row.1)/max(1,total+max(0,-m.fan.saving*12000))),height:15).offset(x:g.size.width*max(0,min(row.2,row.2+row.1))/max(1,total+max(0,-m.fan.saving*12000))) }.frame(height:15);Text(money(row.1,0)).font(.system(size:11)).frame(width:85,alignment:.trailing) } }
   Divider();HStack { Text("TOTAL · sum of all 4 opportunities");Spacer();Text(money(total,0)).fontWeight(.bold) }.font(.system(size:12))
  }
 }
 var bom:some View {
  VStack(alignment:.leading,spacing:14) {
   Text("Product family BOM & purchasing ledger").font(.system(size:20,weight:.semibold))
   Text("\(family.purchases.count) purchase lines · 3 plants · 4 suppliers · \(family.period)").font(.system(size:11)).foregroundStyle(muted)
   ForEach(family.products) { p in
    Text(p.name+" · "+p.volume.formatted()+" assemblies / year").font(.system(size:15,weight:.semibold))
    ForEach(p.bom.indices,id:\.self) { i in let b=p.bom[i];let part=family.parts.first { $0.id==b.part };HStack { Text(part?.name ?? b.description ?? b.part);Spacer();Text("\(b.quantity) × \(money(part?.price ?? b.unit_cost ?? 0))") }.font(.system(size:11)) }
    Divider()
   }
   Text("Approved supplier network").font(.system(size:15,weight:.semibold));ForEach(family.suppliers,id:\.id) { s in Text("\(s.name) · \(s.region)").font(.system(size:11)) }
   Text("Service history · last 12 months").font(.system(size:15,weight:.semibold))
   ForEach(family.products) { p in let records=family.service.filter { $0.product==p.id };HStack { Text(p.name);Spacer();Text("\(records.reduce(0) { $0+$1.spare_units }) spare parts · \(records.map(\.warranty_claims).max() ?? 0) warranty cases · \(money(p.spares+p.warranty)) / assembly") }.font(.system(size:11)) }
   Text("Recent purchase orders").font(.system(size:15,weight:.semibold))
   ForEach(Array(family.purchases.prefix(6)),id:\.po) { r in HStack { Text(r.po);Text(r.date);Text(r.plant);Spacer();Text("\(r.quantity) × \(money(r.unit_price))") }.font(.system(size:10,design:.monospaced)) }
   Text("Linked engineering BOM · \(m.currentDocument?.occurrences ?? 0) CAD instances").font(.system(size:15,weight:.semibold))
   ForEach(m.bomRows) { r in HStack { Text(cleanName(r.name));Spacer();Text(cleanName(r.part_number)).font(.system(size:9,design:.monospaced));Text("×\(r.quantity)") }.font(.system(size:11)) }
  }.padding(20).card()
 }
 var whySheet:some View {
  VStack(alignment:.leading,spacing:15) {
   HStack { Text("Why this part?").font(.system(size:25,weight:.semibold));Spacer();Button("Done") { m.why=false } }
   Text(m.current.title).font(.system(size:17,weight:.semibold));evidence(m.current)
   if m.selected == "fan" { fanTradeoff } else { Text(m.current.reason).font(.system(size:14));Text(m.current.source).font(.system(size:13));Text("The same component is purchased for all three products. Apply the approved design and purchasing standard across 12,000 annual builds; service costs are held constant.").font(.system(size:13));Text(m.current.caution).font(.system(size:12)).foregroundStyle(muted) }
   Spacer(minLength:0)
  }.padding(26).background(.white)
 }
 var fanTradeoff:some View {
  VStack(alignment:.leading,spacing:13) {
   HStack { Picker("Freight",selection:$m.fan.air) { Text("Sea").tag(false);Text("Air").tag(true) }.pickerStyle(.segmented).frame(width:220);Text("Tariff");TextField("Tariff %",value:$m.fan.tariff,format:.number).frame(width:55).textFieldStyle(.roundedBorder);Text("%");Slider(value:$m.fan.tariff,in:0...60,step:1) }.disabled(m.applied("fan"))
   Text("Quoted price → expected landed cost").font(.system(size:13,weight:.semibold))
   landedWaterfall
   Text("Arrival vs next build · days from order").font(.system(size:13,weight:.semibold))
   timeline
   Text(m.fan.recommendation).font(.system(size:13)).lineSpacing(4).fixedSize(horizontal:false,vertical:true).padding(13).frame(maxWidth:.infinity,alignment:.leading).background(base).clipShape(RoundedRectangle(cornerRadius:9))
   Text("Expected defects: 6% × (quote + tariff + freight). Domestic reference: $28, 1% defect rate, 14 days. Baseline service reserve remains in true cost; the incremental import defect allowance is included once in landed cost. Tariff is a scenario assumption.").font(.system(size:10)).foregroundStyle(muted)
  }
 }
 var landedWaterfall:some View {
  let values:[(String,Double,Double)]=[("Quote",16,0),("Tariff",m.fan.duty,16),("Freight",m.fan.freight,16+m.fan.duty),("Defects 6%",m.fan.defects,16+m.fan.duty+m.fan.freight),("Landed",m.fan.landed,0)]
  return HStack(alignment:.bottom,spacing:12) { ForEach(values,id:\.0) { v in VStack(spacing:5) { Text(money(v.1)).font(.system(size:11,weight:.semibold));ZStack(alignment:.bottom) { Color.clear.frame(height:100);Rectangle().fill(v.0 == "Landed" ? ink:positive.opacity(0.7)).frame(height:max(2,v.1/40*100)).offset(y:-v.2/40*100) };Text(v.0).font(.system(size:10)) }.frame(maxWidth:.infinity) } }.padding(12).background(base).clipShape(RoundedRectangle(cornerRadius:9))
 }
 var timeline:some View {
  VStack(spacing:9) {
   Text("Next build · 6 Dec · day 35").font(.system(size:10,weight:.semibold)).frame(maxWidth:.infinity,alignment:.center)
   ForEach([("Domestic",14),("Overseas · sea",56),("Overseas · air",21)],id:\.0) { item in
    HStack { Text(item.0).font(.system(size:10)).frame(width:105,alignment:.leading);GeometryReader { g in ZStack(alignment:.leading) { Capsule().fill(base);Capsule().fill(item.1>35 ? Color.orange:positive).frame(width:g.size.width*Double(item.1)/65);Rectangle().fill(ink).frame(width:2,height:28).offset(x:g.size.width*35/65) } };Text("\(item.1)d").font(.system(size:11)).frame(width:30) }.frame(height:20)
   }
  }
 }
 var familySheet:some View {
  VStack(alignment:.leading,spacing:20) {
   HStack { Text("One approval. Portfolio-wide impact.").font(.system(size:24,weight:.semibold));Spacer();Button("Done") { m.showFamily=false } }
   Text("\(money(m.annualSavings,0)) approved annual savings").font(.system(size:32,weight:.semibold)).foregroundStyle(purple)
   ForEach(family.products) { p in HStack { VStack(alignment:.leading,spacing:5) { Text(p.name).fontWeight(.semibold);Text("\(p.volume.formatted()) annual assemblies × \(money(m.savings))").foregroundStyle(muted) };Spacer();Text(money(Double(p.volume)*m.savings,0)).font(.system(size:20,weight:.semibold)) }.font(.system(size:13));Divider() }
   Text("Engineering approval applies to the linked 3 kW Fusion design. Family savings represent rollout of the same shared-part standard to 5.5 kW PSU and BBU.").font(.system(size:11)).foregroundStyle(muted)
  }.padding(28).background(.white)
 }
 var shortcuts:some View {
  Group { ForEach(1...6,id:\.self) { n in Button("") { m.step(n) }.keyboardShortcut(KeyEquivalent(Character(String(n))),modifiers:[.command,.shift]) };Button("") { m.reset() }.keyboardShortcut("0",modifiers:[.command,.shift]) }.hidden()
 }
}
@main struct FabiqApp: App {
 @StateObject var model=Model()
 var body:some Scene { WindowGroup("fabiq") { ContentView(m:model) }.windowStyle(.hiddenTitleBar).defaultSize(width:820,height:920)
  .commands { CommandMenu("Recording") {
   Toggle("Recording controls",isOn:$model.recording)
   if model.recording { Button("Reset demo",action:model.reset).keyboardShortcut("0",modifiers:[.command,.shift]) }
   Divider()
   ForEach(1...6,id:\.self) { n in Button(["Open cover opportunity","Approve change","Show family impact","Open fan trade-off","Toggle air freight","Open Portfolio"][n-1]) { model.step(n) }.keyboardShortcut(KeyEquivalent(Character(String(n))),modifiers:[.command,.shift]) }
  } }
 }
}
