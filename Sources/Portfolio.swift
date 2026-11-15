import Foundation

struct FamilyData: Decodable {
 struct Plant: Decodable { let id:String; let name:String }
 struct Supplier: Decodable { let id:String; let name:String; let region:String }
 struct Part: Decodable, Identifiable { let id:String; let number:String; let name:String; let price:Double; let proposed:Double; let mass:Double; let lead:Int; let approved:[String]; let confidence:Int }
 struct Product: Decodable, Identifiable { let id:String; let name:String; let location:String; let volume:Int; let other_build:Double; let spares:Double; let warranty:Double; let bom:[BOM]; var build:Double { other_build+54+17+0.96+28 }; var trueCost:Double { build+spares+warranty } }
 struct BOM: Decodable { let part:String; let quantity:Int; let description:String?; let unit_cost:Double? }
 struct Purchase: Decodable { let po:String; let date:String; let product:String; let part:String; let plant:String; let supplier:String; let quantity:Int; let unit_price:Double }
 struct Service: Decodable { let product:String; let part:String; let spare_units:Int; let warranty_claims:Int; let spares_cost_per_assembly:Double; let warranty_cost_per_assembly:Double }
 struct Stage:Decodable,Identifiable { let id:Int;let title:String;let componentNames:[String];let opportunityIds:[String] }
 let stages:[Stage]
 let period:String; let scope:String; let plants:[Plant]; let suppliers:[Supplier]; let parts:[Part]; let products:[Product]; let purchases:[Purchase]; let service:[Service]
 static let shared:FamilyData = {
  let url=Bundle.main.url(forResource:"product-family",withExtension:"json") ?? URL(fileURLWithPath:FileManager.default.currentDirectoryPath).appendingPathComponent("data/product-family.json")
  return try! JSONDecoder().decode(FamilyData.self,from:Data(contentsOf:url))
 }()
 var volume:Int { products.reduce(0) { $0+$1.volume } }
 func part(_ action:String)->Part { parts.first { $0.id == ["vent":"cover","source":"fastener"][action,default:action] }! }
 func units(_ action:String)->Int { purchases.filter { $0.part==part(action).id }.reduce(0) { $0+$1.quantity } }
 func priceRange(_ action:String)->String { let prices=purchases.filter { $0.part==part(action).id }.map(\.unit_price);return "\(money(prices.min() ?? 0))–\(money(prices.max() ?? 0))" }
 func whereUsed(_ action:String)->[Product] { products.filter { $0.bom.contains { $0.part==part(action).id } } }
}
let family=FamilyData.shared
func money(_ n:Double,_ decimals:Int=2)->String { n.formatted(.currency(code:"USD").precision(.fractionLength(decimals))) }
func cleanName(_ value:String)->String { value.trimmingCharacters(in:CharacterSet(charactersIn:"_")).replacingOccurrences(of:"_",with:" ") }
struct FanScenario {
 var air=false
 var tariff=25.0
 var freight:Double { air ? 5.8:1.2 }
 var duty:Double { 16*tariff/100 }
 var defects:Double { (16+duty+freight)*0.06 }
 var landed:Double { 16+duty+freight+defects }
 var saving:Double { 28-landed }
 var days:Int { air ? 21:56 }
 var recommendation:String { if saving < 0 { return "This option costs \(money(-saving)) more per unit after landed costs. Retain the domestic fan; it arrives before the build and avoids the import reliability risk." }; return air ? "Air arrives 14 days before the next build, but saves only \(money(saving)) per unit. Qualify the overseas fan before switching; retain the domestic source until reliability is confirmed." : "Sea freight misses the next build by 21 days. Keep the domestic fan for this build; evaluate air freight or schedule the overseas source for a later build. The lower quote alone does not justify a switch." }
}
extension Opportunity {
 var partInfo:FamilyData.Part { family.part(id) }
 var subtitle:String { id == "vent" ? "More open area for airflow · reuse a portfolio cover" : id == "latch" ? "$17 custom latch − $8 standard latch = $9 per unit" : id == "source" ? "Two fasteners × ($0.48 − $0.18) = $0.60 per unit" : "Balance landed cost, reliability and the next build date" }
 var quantity:Int { id == "source" ? 2:1 }
 var proposedLead:Int { id == "vent" ? 14 : id == "latch" ? 14:7 }
 var proposedMass:Double { id == "vent" ? 0.352 : id == "latch" ? 0.013:partInfo.mass }
}
