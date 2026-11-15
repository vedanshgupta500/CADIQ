import AppKit
let destination = URL(fileURLWithPath:CommandLine.arguments[1])
try FileManager.default.createDirectory(at:destination,withIntermediateDirectories:true)
for size in [16,32,128,256,512] {
 for scale in [1,2] {
  let pixels=size*scale
  let bitmap=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:pixels,pixelsHigh:pixels,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
  bitmap.size=NSSize(width:pixels,height:pixels)
  NSGraphicsContext.saveGraphicsState()
  NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:bitmap)
  let p=CGFloat(pixels)
  let rect=NSRect(x:p*0.06,y:p*0.06,width:p*0.88,height:p*0.88)
  NSColor(calibratedRed:0.32,green:0.20,blue:0.76,alpha:1).setFill()
  NSBezierPath(roundedRect:rect,xRadius:p*0.19,yRadius:p*0.19).fill()
  let attrs:[NSAttributedString.Key:Any]=[.font:NSFont.systemFont(ofSize:p*0.81,weight:.bold),.foregroundColor:NSColor.white]
  let text="f" as NSString
  let measured=text.size(withAttributes:attrs)
  text.draw(at:NSPoint(x:(p-measured.width)/2,y:(p-measured.height)/2+p*0.025),withAttributes:attrs)
  NSGraphicsContext.restoreGraphicsState()
  let suffix=scale==2 ? "@2x":""
  try bitmap.representation(using:.png,properties:[:])!.write(to:destination.appendingPathComponent("icon_\(size)x\(size)\(suffix).png"))
 }
}
