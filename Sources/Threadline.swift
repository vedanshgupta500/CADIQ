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
 Opportunity(id:"vent",title:"Reuse the existing vented cover (FAB-PSU-CVR-V12)",category:"MANUFACTURING REUSE",part:"FB_V3_PSU_COVER_ → FAB-PSU-CVR-V12",saving:14.4,before:"Bespoke cover · $54.00",after:"12-slot high-flow grille · $39.60",reason:"Replace the closed cover panel with a broad 12-slot ventilation grille. Approval cuts large openings across two-thirds of the real PSU cover and exports the revised STEP.",source:"PIR-1042 · Cover tooling\n1 × ($54.00 − $39.60) = $14.40 / PSU",caution:"Engineering review required · Airflow, EMI, electrical clearance and enclosure protection must be validated before release."),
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
final class Model: ObservableObject {
 @Published var selected = "vent"
 @Published var tab = "Opportunities"
 @Published var why = false
 @Published var showFamily = false
 @Published var recording = false
 @Published var fan = FanScenario()
 @Published var animatedSavings = 0.0
 @Published var states: [String:String] = [:]
 @Published var connected = false
 @Published var message = "Review the shared-part opportunities and approve an engineering change."
 @Published var documents: [FusionDocument] = []
 @Published var documentID = ""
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
   connected = state.version >= 2 && Date().timeIntervalSince1970-state.time < 12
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
  if ["vent","latch","source","fan","reset","undo","export","focus"].contains(action) && !canApply { message="Link a supported PSU document before applying a change."; return }
  let id=UUID().uuidString
  do {
   let data=try JSONSerialization.data(withJSONObject:["id":id,"action":action,"document_id":documentID,"fan_plan":["air":fan.air,"tariff":fan.tariff,"landed":fan.landed,"saving":fan.saving]])
   try data.write(to:bridgeDir.appendingPathComponent("command.json"),options:.atomic)
   pending=(id,action,documentID); busy=true
   message = action == "link" ? "Linking your Fusion design…":"Applying your change in Fusion. You can continue reviewing the portfolio."
  } catch { message=error.localizedDescription }
 }
 func approve() { send(selected) }
 func reset() { send("reset") }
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
