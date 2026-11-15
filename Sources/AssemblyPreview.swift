import SwiftUI
import SceneKit
import AppKit

struct PreviewMeshSnapshot:Decodable { let version:Int;let document_id:String;let revision:String;let bodies:[PreviewMeshBody] }
struct PreviewMeshBody:Decodable {
 let name:String;let path:String;let stage:Int;let action:String
 let vertices:[Float];let normals:[Float];let indices:[UInt32]
}

struct AssemblyPreview:NSViewRepresentable {
 let bodies:[PreviewMeshBody]
 let revision:String
 let stage:Int
 let exploded:Bool
 let highlighted:String
 let color:String
 let cameraRevision:Int
 func makeCoordinator()->Coordinator { Coordinator() }
 func makeNSView(context:Context)->SCNView {
  let view=SCNView(frame:NSRect(x:0,y:0,width:760,height:350));view.scene=SCNScene();view.backgroundColor=NSColor(calibratedRed:0.94,green:0.95,blue:0.975,alpha:1)
  view.antialiasingMode = .multisampling4X;view.allowsCameraControl=true;view.autoenablesDefaultLighting=false
  view.setAccessibilityLabel("Interactive assembly preview")
  view.defaultCameraController.interactionMode = .orbitTurntable
  context.coordinator.install(view)
  return view
 }
 func updateNSView(_ view:SCNView,context:Context) { context.coordinator.update(view,bodies:bodies,revision:revision,stage:stage,exploded:exploded,highlighted:highlighted,color:color,cameraRevision:cameraRevision) }
 final class Coordinator {
  var identity=""
  var nodes:[(SCNNode,PreviewMeshBody,NSColor)]=[]
  var camera=SCNNode()
  var lastExploded=false
  var lastState=""
  var lastCameraRevision = -1
  func resetCamera(_ view:SCNView,_ exploded:Bool) {
   view.defaultCameraController.stopInertia()
   camera.position=SCNVector3(3.6,5.5,8.0);camera.look(at:SCNVector3(0,exploded ? 0.7:0.2,0))
   camera.camera?.orthographicScale=exploded ? 2.3:1.7
   view.pointOfView=camera;view.defaultCameraController.pointOfView=camera
   view.defaultCameraController.target=SCNVector3(0,exploded ? 0.7:0.2,0)
  }
  func install(_ view:SCNView) {
   guard let scene=view.scene else { return }
   camera.camera=SCNCamera();camera.camera?.usesOrthographicProjection=true;camera.camera?.orthographicScale=2.0
   camera.camera?.zNear=0.01;camera.camera?.zFar=100
   camera.camera?.wantsHDR=true;camera.camera?.wantsExposureAdaptation=false;camera.camera?.exposureOffset = -0.8
   camera.position=SCNVector3(3.6,5.5,8.0);camera.look(at:SCNVector3(0,0.4,0));scene.rootNode.addChildNode(camera);view.pointOfView=camera
   view.defaultCameraController.target=SCNVector3(0,0.4,0)
   let ambient=SCNNode();ambient.light=SCNLight();ambient.light?.type = .ambient;ambient.light?.intensity=280;scene.rootNode.addChildNode(ambient)
   for (position,intensity) in [(SCNVector3(-3,7,5),700.0),(SCNVector3(4,4,-4),400.0)] {
    let light=SCNNode();light.light=SCNLight();light.light?.type = .omni;light.light?.intensity=intensity;light.position=position;scene.rootNode.addChildNode(light)
   }
  }
  func baseColor(_ b:PreviewMeshBody)->NSColor {
   if b.name.contains("PCB_") { return NSColor(calibratedRed:0.12,green:0.39,blue:0.31,alpha:1) }
   if b.action=="fan" { return NSColor(calibratedRed:0.20,green:0.23,blue:0.29,alpha:1) }
   return NSColor(calibratedRed:0.63,green:0.67,blue:0.74,alpha:1)
  }
  func tint(_ name:String)->NSColor {
   switch name { case "Cyan":return NSColor(calibratedRed:0.02,green:0.69,blue:0.91,alpha:1);case "Amber":return NSColor(calibratedRed:1,green:0.56,blue:0.05,alpha:1);default:return NSColor(calibratedRed:0.49,green:0.30,blue:0.92,alpha:1) }
  }
  func update(_ view:SCNView,bodies:[PreviewMeshBody],revision:String,stage:Int,exploded:Bool,highlighted:String,color:String,cameraRevision:Int) {
   let key=revision
   if identity != key {
    nodes.forEach { $0.0.removeFromParentNode() };nodes=[];identity=key;lastState=""
    for b in bodies {
     let vertexData=b.vertices.withUnsafeBufferPointer { Data(buffer:$0) }
     let normalData=b.normals.withUnsafeBufferPointer { Data(buffer:$0) }
     let vertices=SCNGeometrySource(data:vertexData,semantic:.vertex,vectorCount:b.vertices.count/3,usesFloatComponents:true,componentsPerVector:3,bytesPerComponent:4,dataOffset:0,dataStride:12)
     let normals=SCNGeometrySource(data:normalData,semantic:.normal,vectorCount:b.normals.count/3,usesFloatComponents:true,componentsPerVector:3,bytesPerComponent:4,dataOffset:0,dataStride:12)
     let indices=b.indices.withUnsafeBufferPointer { Data(buffer:$0) }
     let elements=SCNGeometryElement(data:indices,primitiveType:.triangles,primitiveCount:b.indices.count/3,bytesPerIndex:4)
     let geometry=SCNGeometry(sources:[vertices,normals],elements:[elements]);let material=SCNMaterial()
     let neutral=baseColor(b);material.diffuse.contents=neutral;material.lightingModel = .physicallyBased;material.metalness.contents=0.35;material.roughness.contents=0.48;material.isDoubleSided=true;geometry.materials=[material]
     let node=SCNNode(geometry:geometry);node.name=b.name;view.scene?.rootNode.addChildNode(node);nodes.append((node,b,neutral))
    }
   }
   let state="\(key)|\(stage)|\(exploded)|\(highlighted)|\(color)|\(cameraRevision)"
   guard lastState != state else { return };lastState=state
   SCNTransaction.begin();SCNTransaction.animationDuration=0.7;SCNTransaction.animationTimingFunction=CAMediaTimingFunction(name:.easeInEaseOut)
   for (node,b,neutral) in nodes {
    node.isHidden=b.stage>stage
    var delta=SCNVector3Zero
    if exploded {
     switch b.stage {
     case 2:delta=SCNVector3(0,1.25,0)
     case 3:delta=SCNVector3(0.35,0.55,1.1)
     case 4:delta=SCNVector3(0.15,1.7,-0.4)
     case 5:delta=SCNVector3(0.95,0.5,0)
     default:delta=b.name.contains("PSU_BASE_") ? SCNVector3(0,-0.35,0):SCNVector3(0,0.15,0)
     }
    }
    node.position=delta
    let selected=exploded && !highlighted.isEmpty && b.action==highlighted
    node.geometry?.firstMaterial?.diffuse.contents=selected ? tint(color):neutral
    node.geometry?.firstMaterial?.emission.contents=NSColor.black
    node.geometry?.firstMaterial?.metalness.contents=selected ? 0.08:0.35
   }
   if lastExploded != exploded || lastCameraRevision != cameraRevision { resetCamera(view,exploded);lastExploded=exploded;lastCameraRevision=cameraRevision }
   SCNTransaction.commit()
  }
 }
}
