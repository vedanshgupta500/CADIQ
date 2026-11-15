// swift-tools-version: 6.0
import PackageDescription
let package = Package(name: "Fabiq", platforms: [.macOS(.v14)], targets: [.executableTarget(name: "Fabiq", path: "Sources", swiftSettings: [.swiftLanguageMode(.v5)])])
