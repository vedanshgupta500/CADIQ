import SwiftUI
import AppKit

let purple = Color(red: 0.32, green: 0.20, blue: 0.76)
let base = Color(red: 0.965, green: 0.973, blue: 0.985)
let ink = Color(red: 0.08, green: 0.12, blue: 0.20)
let muted = Color(red: 0.31, green: 0.36, blue: 0.43)
let line = Color(red: 0.85, green: 0.88, blue: 0.92)
let positive = Color(red: 0.04, green: 0.40, blue: 0.29)
let panel = Color.white
let bridgeDir = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent("Library/Application Support/Threadline")
struct Opportunity: Identifiable {
 let id: String; let title: String; let category: String; let part: String; let saving: Double; let before: String; let after: String; let reason: String; let source: String; let caution: String
}
let opportunities = [
 Opportunity(id:"vent",title:"Open up the high-flow grille",category:"MANUFACTURING REUSE",part:"FB_V3_PSU_COVER_ → FAB-PSU-CVR-V12",saving:14.4,before:"Bespoke cover · $54.00",after:"12-slot high-flow grille · $39.60",reason:"Replace the closed cover panel with a broad 12-slot ventilation grille. Approval cuts large openings across two-thirds of the real PSU cover and exports the revised STEP.",source:"PIR-1042 · Cover tooling\n1 × ($54.00 − $39.60) = $14.40 / PSU",caution:"Engineering review required · Airflow, EMI, electrical clearance and enclosure protection must be validated before release."),
 Opportunity(id:"latch",title:"Standardize the latch access hole",category:"PART CONSOLIDATION",part:"FB_V3_PSU_LATCH_ → FAB-PSU-LATCH-D4",saving:9,before:"Custom latch · $17.00",after:"Standard 4 mm bore · $8.00",reason:"Bring the existing latch onto the portfolio's access-hole standard. Approval bores a 4 mm hole through the real latch solid; the surrounding assembly is retained.",source:"MAP-008 · Latch family M-2042\n1 × ($17.00 − $8.00) = $9.00 / PSU",caution:"Engineering review required · Check latch retention, fatigue and tool access before release."),
 Opportunity(id:"source",title:"Consolidate the M3×9 fasteners",category:"PRICE HARMONIZATION",part:"90236A120 M3×9 · 2 CAD instances",saving:0.6,before:"Spot buy · $0.48 each",after:"Portfolio contract · $0.18 each",reason:"The imported assembly contains two M3×9 Torx fasteners. Map both occurrences to the existing contract part in the PSU BOM. This sourcing change preserves their geometry.",source:"INV-2208 · Material M-4010\n2 × ($0.48 − $0.18) = $0.60 / PSU",caution:"Procurement review required · Confirm fastener grade, coating and contract eligibility before release."),
 Opportunity(id:"fan",title:"Re-source the 80 mm fan",category:"RE-SOURCING",part:"FAN-80-48V-DOM → FAN-80-48V-INT",saving:5.528,before:"Domestic fan · $28.00",after:"Overseas fan · $16.00 quoted",reason:"Compare the current domestic fan against an overseas alternative. Include tariff, freight and expected defect cost, then check arrival against the next build.",source:"RFQ-8048 · Cooling family",caution:"Sourcing approval records a purchasing decision; fan geometry is unchanged. Qualification and reliability review remain required.")
]
struct FusionDocument: Decodable, Identifiable {
 let id: String
 let name: String
 let project: String
 let active: Bool
 let supported: Bool
 let applied: [String]
 let occurrences: Int
 let preview: String?
 let preview_revision: String?
 let export_path: String?
 let fan_plan:String?
 let stage:String?
 let exploded:String?
 let staged_mode:String?
 let preview_annotations:String?
}
struct FusionState: Decodable {
 let version: Int
 let time: Double
 let active_id: String?
 let linked_id: String?
 let documents: [FusionDocument]
}
struct BOMRow: Decodable, Identifiable {
 var id: String { part_number }
 let part_number: String
 let name: String
 let quantity: Int
}
struct BOMSnapshot: Decodable {
 let document_id: String
 let rows: [BOMRow]
}
struct PreviewAnnotation:Decodable,Identifiable { let id:String;let name:String;let saving:String;let x:Double;let y:Double }
final class Model: ObservableObject {
 @Published var currentStage=1
 @Published var isExploded=false
 @Published var previewExploded=false
 @Published var previewHighlight=false
 @Published var previewPart="vent"
 @Published var previewColor="Violet"
 @Published var previewCameraRevision=0
 @Published var previewMeshes:[PreviewMeshBody]=[]
 @Published var previewMeshRevision=""
 @Published var previewMeshMessage="Link the PSU to load its current solid geometry."
 var meshFileRevision=""
 @Published var annotations:[PreviewAnnotation]=[]
 @Published var stagedFlow = ProcessInfo.processInfo.environment["FABIQ_LEGACY_VIEW"] != "1"
 var available:[Opportunity] { stagedFlow ? opportunities.filter { o in family.stages.filter { $0.id<=currentStage }.flatMap(\.opportunityIds).contains(o.id) }:opportunities }
 var stageTitle:String { family.stages.first { $0.id==currentStage }?.title ?? "Enclosure" }
 func nextStage() { if currentStage<5 { send("stage") } }
 func toggleExplode() {
  recordInteraction(previewExploded ? "preview.collapse":"preview.explode")
  previewExploded.toggle()
  previewHighlight=previewExploded
  if !applied(previewPart) { previewPart=opportunities.first { applied($0.id) }?.id ?? "" }
 }
 func clearPreview() { previewExploded=false;previewHighlight=false;previewColor="Violet" }
 func recordInteraction(_ label:String) {
  guard recording else { return }
  let value:[String:Any]=["time":Date().timeIntervalSince1970,"label":label,"document":documentID,"stage":currentStage,"tab":tab,"selected":selected]
  guard var data=try? JSONSerialization.data(withJSONObject:value) else { return };data.append(10)
  let url=bridgeDir.appendingPathComponent("interaction-events.jsonl")
  if !FileManager.default.fileExists(atPath:url.path) { FileManager.default.createFile(atPath:url.path,contents:nil) }
  if let handle=try? FileHandle(forWritingTo:url) { defer { try? handle.close() };_ = try? handle.seekToEnd();try? handle.write(contentsOf:data) }
 }
 func loadPreviewMesh() {
  let ident=documentID
  let path=bridgeDir.appendingPathComponent("mesh-"+ident+".json")
  guard let values=try? path.resourceValues(forKeys:[.contentModificationDateKey]),let modified=values.contentModificationDate else { return }
  let revision=ident+String(modified.timeIntervalSince1970)
  guard revision != meshFileRevision else { return }
  meshFileRevision=revision
  DispatchQueue.global(qos:.userInitiated).async {
   do {
    let mesh=try JSONDecoder().decode(PreviewMeshSnapshot.self,from:Data(contentsOf:path))
    guard mesh.version==1 && mesh.document_id==ident else { return }
    DispatchQueue.main.async {
     guard self.documentID==ident else { return }
     self.previewMeshes=mesh.bodies;self.previewMeshRevision=mesh.revision;self.previewMeshMessage="\(mesh.bodies.count) solids · current linked design · drag to orbit, scroll to zoom"
    }
   } catch { DispatchQueue.main.async { self.previewMeshMessage="Preview geometry could not be loaded. Relink the Fusion design to refresh it." } }
  }
 }
 func setStagedFlow(_ on:Bool) { stagedFlow=on;send("staged_mode") }

 @Published var selected = "vent"
 @Published var tab = "Opportunities" { didSet { if oldValue == "Preview" && tab != "Preview" { clearPreview() } } }
 @Published var why = false
 @Published var showFamily = false
 @Published var recording = false
 @Published var fan = FanScenario()
 @Published var animatedSavings = 0.0
 @Published var states: [String:String] = [:]
 @Published var connected = false
 @Published var message = "Review the shared-part opportunities and approve an engineering change."
 @Published var documents: [FusionDocument] = []
 @Published var documentID = "" { didSet { if oldValue != documentID { clearPreview();previewMeshes=[];meshFileRevision="" } } }
 @Published var linkedID = ""
 @Published var activeID = ""
 @Published var followActive = false
 @Published var bomRows: [BOMRow] = []
 @Published var previewImage: NSImage?
 @Published var exportPath = ""
 @Published var activity: [String] = []
 @Published var busy = false
 @Published var thinking = false
 @Published var aiNotes: [String:String] = [:]
 var pending: (String,String,String)?
 var previewRevision = ""
 var timer: Timer?
 var current: Opportunity { opportunities.first { $0.id == selected }! }
 var currentDocument: FusionDocument? { documents.first { $0.id == documentID } }
 var canApply: Bool { connected && documentID == linkedID && currentDocument?.supported == true }
 var savings: Double { opportunities.filter { applied($0.id) }.reduce(0) { $0 + saving($1) } }
 var annualOpportunity:Double { opportunities.reduce(0) { $0 + saving($1)*Double(family.volume) } }
 var annualSavings:Double { savings*Double(family.volume) }
 func saving(_ o:Opportunity)->Double { o.id == "fan" ? fan.saving:o.saving }
 func step(_ n:Int) {
  switch n {
  case 1: tab="Opportunities";selected="vent";why=false;showFamily=false
  case 2: if !applied(selected) { approve() }
  case 3: why=false;showFamily=true
  case 4: showFamily=false;tab="Opportunities";selected="fan";why=true
  case 5: if !applied("fan") { fan.air.toggle() }
  case 6: tab="Portfolio";why=false;showFamily=false
  default:break
  }
 }
 func applied(_ id: String) -> Bool { currentDocument?.applied.contains(id) == true }
 init() {
  try? FileManager.default.createDirectory(at: bridgeDir, withIntermediateDirectories: true)
  poll()
  timer = Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { [weak self] _ in self?.poll() }
 }
 func poll() {
  let previousActive = activeID
  if let data = try? Data(contentsOf:bridgeDir.appendingPathComponent("fusion-state.json")), let state = try? JSONDecoder().decode(FusionState.self,from:data) {
   var heartbeat=state.time
   if let beat=try? Data(contentsOf:bridgeDir.appendingPathComponent("heartbeat.json")),let value=try? JSONSerialization.jsonObject(with:beat) as? [String:Any],let time=value["time"] as? Double { heartbeat=max(heartbeat,time) }
   connected = state.version >= 2 && Date().timeIntervalSince1970-heartbeat < 12
   documents = state.documents
   linkedID = state.linked_id ?? ""
   activeID = state.active_id ?? ""
   if documentID.isEmpty || !documents.contains(where: { $0.id == documentID }) {
    documentID = documents.first { $0.id == linkedID }?.id ?? documents.first { $0.active && $0.supported }?.id ?? documents.first { $0.supported }?.id ?? documents.first?.id ?? ""
   }
   if followActive && previousActive != activeID && !busy, let active = documents.first(where: { $0.id == activeID }), active.supported {
    documentID = active.id
    if linkedID != active.id { send("link") }
   }
   if let doc = currentDocument {
    if let mode=doc.staged_mode { stagedFlow = mode == "true" }
    let stage=Int(doc.stage ?? "") ?? 1
    if stage != currentStage {
     currentStage=stage
     if let action=family.stages.first(where: { $0.id==stage })?.opportunityIds.first { selected=action }
    }
    UserDefaults.standard.set(stage,forKey:"fabiq.stage."+doc.id)
    isExploded = doc.exploded == "true"
    if let raw=doc.preview_annotations,let data=raw.data(using:.utf8),let labels=try? JSONDecoder().decode([PreviewAnnotation].self,from:data) { annotations=labels } else { annotations=[] }

    if doc.applied.contains("fan"), let raw=doc.fan_plan, let data=raw.data(using:.utf8), let plan=try? JSONSerialization.jsonObject(with:data) as? [String:Any] { fan=FanScenario(air:plan["air"] as? Bool ?? false,tariff:plan["tariff"] as? Double ?? 25) }
    states = Dictionary(uniqueKeysWithValues:doc.applied.map { ($0,"Applied in Fusion") })
    exportPath = doc.export_path ?? ""
    let rev = doc.id+(doc.preview_revision ?? "")
    if previewRevision != rev {
     previewRevision=rev
     previewImage = doc.preview.flatMap { NSImage(contentsOfFile:$0) }
    }
   } else { states=[:]; previewImage=nil; exportPath="" }
  } else { connected=false }
  if let data = try? Data(contentsOf:bridgeDir.appendingPathComponent("psu-bom.json")), let snapshot = try? JSONDecoder().decode(BOMSnapshot.self,from:data), snapshot.document_id == documentID { bomRows=snapshot.rows }
  else { bomRows=[] }
  loadPreviewMesh()
  guard let (id,action,targetID) = pending else { return }
  if let data = try? Data(contentsOf:bridgeDir.appendingPathComponent("result-\(id).json")), let result = try? JSONSerialization.jsonObject(with:data) as? [String:Any] {
   pending=nil; busy=false
   let ok = result["ok"] as? Bool == true
   message = (ok ? "":"Fusion: ")+(result["message"] as? String ?? "No result message")
   if ok && action == "reset" { fan=FanScenario();selected="vent";tab="Opportunities";why=false;showFamily=false }
   activity.insert(message,at:0)
   if ok && action == "import_psu" { documentID=linkedID }
   if targetID != documentID && !targetID.isEmpty { message += " (Completed for the previously selected document.)" }
  }
 }
 func send(_ action: String) {
  guard !busy else { return }
  if ["vent","latch","source","fan","reset","undo","export","focus","stage","explode","staged_mode"].contains(action) && !canApply { message="Link a supported PSU document before applying a change."; return }
  recordInteraction(action)
  let id=UUID().uuidString
  do {
   let data=try JSONSerialization.data(withJSONObject:["id":id,"action":action,"document_id":documentID,"stage":min(5,currentStage+1),"explode":!isExploded,"staged_mode":stagedFlow,"fan_plan":["air":fan.air,"tariff":fan.tariff,"landed":fan.landed,"saving":fan.saving]])
   try data.write(to:bridgeDir.appendingPathComponent("command.json"),options:.atomic)
   pending=(id,action,documentID); busy=true
   message = action == "link" ? "Linking your Fusion design…":"Applying your change in Fusion. You can continue reviewing the portfolio."
  } catch { message=error.localizedDescription }
 }
 func analyze() {
  guard !thinking else { return }
  thinking=true
  let action=selected
  DispatchQueue.global(qos:.userInitiated).async {
   do {
    let config=try JSONSerialization.jsonObject(with:Data(contentsOf:bridgeDir.appendingPathComponent("config.json"))) as! [String:Any]
    let project=config["project"] as! String
    let process=Process();process.executableURL=URL(fileURLWithPath:"/usr/bin/env");process.arguments=["python3",project+"/scripts/codex_suggest.py",action]
    let output=Pipe();let errors=Pipe();process.standardOutput=output;process.standardError=errors
    try process.run()
    let data=output.fileHandleForReading.readDataToEndOfFile();process.waitUntilExit()
    guard process.terminationStatus==0 else { throw NSError(domain:"fabiq",code:1,userInfo:[NSLocalizedDescriptionKey:String(data:errors.fileHandleForReading.readDataToEndOfFile(),encoding:.utf8) ?? "Check Codex login."]) }
    let result=try JSONSerialization.jsonObject(with:data) as! [String:Any]
    DispatchQueue.main.async { self.thinking=false;self.aiNotes[action]=(result["recommendation"] as? String ?? "")+"\n"+(result["engineering_review"] as? String ?? "");self.message="Analysis complete. Engineering approval remains required." }
   } catch { DispatchQueue.main.async { self.thinking=false;self.message=error.localizedDescription } }
  }
 }
 func approve() { send(selected) }
 func reset() { clearPreview();send("reset") }
 func undo() {
  if let last = currentDocument?.applied.last { selected=last }
  send("undo")
 }
 func useActive() {
  guard let doc=documents.first(where: { $0.id == activeID }) else { message="No active Fusion design was found.";return }
  documentID=doc.id
  if doc.supported { send("link") } else { message="The active document has no mapped PSU components. Choose the OCP PSU STEP." }
 }
 func revealExport() {
  guard !exportPath.isEmpty else { return }
  NSWorkspace.shared.activateFileViewerSelecting([URL(fileURLWithPath:exportPath)])
 }

}

struct CardSurface: ViewModifier {
 func body(content: Content) -> some View {
  content.background(Color.white).clipShape(RoundedRectangle(cornerRadius:14))
   .overlay(RoundedRectangle(cornerRadius:14).stroke(line, lineWidth:1))
 }
}
extension View { func card() -> some View { modifier(CardSurface()) } }
