import SwiftUI

extension ContentView {
 var stageBar:some View {
  VStack(alignment:.leading,spacing:9) {
   HStack {
    VStack(alignment:.leading,spacing:4) {
     Text(m.currentStage == 5 ? "Design complete · Stage 5 of 5":"Stage \(m.currentStage) of 5 · \(m.stageTitle)").font(.system(size:14,weight:.semibold))
     Text("Build the new PSU. Match each part against proven portfolio BOMs.").font(.system(size:10)).foregroundStyle(muted)
    }
    Spacer()
    if m.currentStage<5 { Button("Next stage",action:m.nextStage).buttonStyle(.borderedProminent).tint(purple).disabled(m.busy || !m.canApply) }
    else { Button("Open Preview") { m.tab="Preview" }.buttonStyle(.bordered) }
   }
   HStack(spacing:5) { ForEach(1...5,id:\.self) { n in Capsule().fill(n<=m.currentStage ? purple:line).frame(height:4) } }
  }.padding(14).card()
 }
 var enclosureReady:some View {
  VStack(alignment:.leading,spacing:12) {
   Label("Enclosure ready",systemImage:"shippingbox").font(.system(size:19,weight:.semibold))
   Text("The baseplate and electronics establish the new 3 kW design. Add the top cover to find the first match in the 5.5 kW PSU and battery backup BOMs.").font(.system(size:13)).foregroundStyle(muted)
   HStack { Text("3 kW PSU · Texas · 2,000 / yr");Text("✓ 5.5 kW PSU · Mexico · 6,000 / yr");Text("✓ BBU · Malaysia · 4,000 / yr") }.font(.system(size:10))
  }.padding(20).frame(maxWidth:.infinity,alignment:.leading).card()
 }
 func pastBOM(_ o:Opportunity)->some View {
  let number=["vent":"FAB-PSU-CVR-V12","latch":"FAB-PSU-LATCH-D4","source":"FST-M3-9-CONTRACT","fan":"FAN-80-48V-INT"][o.id] ?? o.partInfo.number
  return VStack(alignment:.leading,spacing:7) {
   Label("FOUND IN PAST BOMS",systemImage:"checkmark.seal.fill").font(.system(size:9,weight:.bold)).foregroundStyle(positive)
   Text("5.5 kW PSU (Mexico, 6,000/yr) and BBU (Malaysia, 4,000/yr) use \(number) at \(money(o.partInfo.proposed)) · \(o.partInfo.confidence)% match.").font(.system(size:11)).fixedSize(horizontal:false,vertical:true)
   HStack(spacing:6) { Text("New 3 kW PSU");Text("✓ 5.5 kW PSU");Text("✓ BBU") }.font(.system(size:9,weight:.medium)).foregroundStyle(positive)
   if o.id == "fan" { Text("Comparable portfolio fan · overseas qualification remains pending.").font(.system(size:9)).foregroundStyle(muted) }
  }.padding(11).frame(maxWidth:.infinity,alignment:.leading).background(positive.opacity(0.06)).clipShape(RoundedRectangle(cornerRadius:9))
 }
 var explodedPreview:some View {
  VStack(alignment:.leading,spacing:16) {
   HStack { VStack(alignment:.leading,spacing:5) { Text("Engineering Preview").font(.system(size:22,weight:.semibold));Text("Explore your design in fabiq. Fusion stays in its engineering view.").font(.system(size:11)).foregroundStyle(muted) };Spacer();Button("Reset view") { m.previewCameraRevision += 1 }.font(.system(size:10));Button(m.previewExploded ? "Collapse":"Explode",action:m.toggleExplode).buttonStyle(.borderedProminent).tint(purple).disabled(m.previewMeshes.isEmpty) }
   if m.previewExploded {
    HStack(spacing:10) {
     Picker("Changed part",selection:$m.previewPart) { if opportunities.filter({m.applied($0.id)}).isEmpty { Text("No approved changes").tag("") };ForEach(opportunities.filter { m.applied($0.id) }) { o in Text(o.partInfo.name).tag(o.id) } }.frame(maxWidth:270)
     Toggle("Highlight",isOn:$m.previewHighlight).toggleStyle(.switch).controlSize(.mini)
     ForEach(["Violet","Cyan","Amber"],id:\.self) { name in Button(name) { m.recordInteraction("preview.color."+name);m.previewColor=name;m.previewHighlight=true }.buttonStyle(.bordered).tint(m.previewColor == name ? purple:muted).accessibilityLabel("Highlight in \(name)") }
     Button("Clear highlight") { m.recordInteraction("preview.clear");m.previewHighlight=false }.font(.system(size:10))
    }.font(.system(size:10))
   }
   if m.previewMeshes.isEmpty { ContentUnavailableView("Geometry preview",systemImage:"cube.transparent",description:Text(m.previewMeshMessage)).frame(height:300) }
   else { AssemblyPreview(bodies:m.previewMeshes,revision:m.previewMeshRevision,stage:m.currentStage,exploded:m.previewExploded,highlighted:m.previewHighlight ? m.previewPart:"",color:m.previewColor,cameraRevision:m.previewCameraRevision).frame(height:350).clipShape(RoundedRectangle(cornerRadius:10)) }
   Text(m.previewMeshMessage).font(.system(size:10)).foregroundStyle(muted)
   if m.previewExploded && m.previewHighlight,let o=opportunities.first(where:{$0.id==m.previewPart}),m.applied(o.id) {
    HStack { Label(o.partInfo.name,systemImage:"checkmark.circle.fill");Spacer();Text(money(m.saving(o)*12000,0)+" / yr") }.font(.system(size:12,weight:.semibold)).foregroundStyle(purple)
   }
   Text("Highlight colors are temporary in this view. Collapse or leave Preview to clear them.").font(.system(size:10)).foregroundStyle(muted)
   Text("Synthetic USD · 12,000 annual family builds · real Fusion geometry").font(.system(size:10)).foregroundStyle(muted)
  }.padding(18).card()
 }
}
